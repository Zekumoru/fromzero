"""One-way review transfer. Never mutate the collection or initiate AnkiWeb sync."""
import base64
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path

import requests

from .collection import KANJI_MODEL, KANJI_DECK, SVG_SOURCE

SITE = "https://jfz-kanji-zeku.zekumoru-dgh.chatgpt.site"
TOKEN = re.compile(r"JFZ1\.([A-Za-z0-9_-]{43})\.([0-9a-f]{64})")
BATCH = 2000


class TrainerError(Exception):
    """Only these curated messages may be displayed in Anki."""


def events(col):
    # The original deck of a filtered card is in odid. Internal deck names use US.
    # No note HTML, personal tags, deck names or Anki IDs other than revlog time
    # are included in the HTTP request.
    rows = col.db.all("""
        SELECT c.id,n.flds,c.ivl FROM cards c
        JOIN notes n ON n.id=c.nid JOIN notetypes nt ON nt.id=n.mid
        JOIN decks d ON d.id=CASE WHEN c.odid!=0 THEN c.odid ELSE c.did END
        WHERE c.ord=0 AND nt.name=? AND (d.name=? OR d.name LIKE ?)
        """, KANJI_MODEL, KANJI_DECK, KANJI_DECK + "\x1f%")
    glyphs = {}
    seen = set()
    intervals = {}
    for cid, fields, interval in rows:
        match = SVG_SOURCE.search(fields.split("\x1f", 1)[0])
        if not match:
            continue
        glyph = chr(int(match.group(1), 16))
        if glyph in seen:
            raise TrainerError("Duplicate forward kanji. Check the source deck before uploading.")
        seen.add(glyph)
        glyphs[cid] = glyph
        intervals[glyph] = interval
    if not glyphs:
        raise TrainerError("No forward JFZ Kanji cards found in this profile.")
    records = []
    ids = list(glyphs)
    for start in range(0, len(ids), 400):
        chunk = ids[start:start + 400]
        marks = ",".join("?" for _ in chunk)
        for t, cid, ease, kind in col.db.all(
            f"SELECT id,cid,ease,type FROM revlog WHERE cid IN ({marks}) "
            "AND ease BETWEEN 1 AND 4 AND type BETWEEN 0 AND 3", *chunk
        ):
            records.append([t, glyphs[cid], ease, kind])
    # Attach the current interval (days) only to the most recent answer.
    # Resending that same answer also backfills intervals on pre-2.4 imports.
    records.sort()
    pending = set(intervals)
    for row in reversed(records):
        if row[1] in pending:
            row.append(intervals[row[1]])
            pending.remove(row[1])
    return records


def pairing_request():
    # Keep the temporary private key in this process only.
    private = subprocess.run(["/usr/bin/openssl", "genrsa", "2048"], check=True,
                             capture_output=True, timeout=15).stdout
    public = subprocess.run(["/usr/bin/openssl", "rsa", "-pubout", "-outform", "DER"],
                            input=private, capture_output=True, check=True, timeout=10).stdout
    return private, base64.b64encode(public).decode("ascii")


def open_code(private, code):
    try:
        box = base64.b64decode(code.strip(), validate=True)
        if len(box) != 256:
            raise ValueError()
        # The file contains ciphertext only. The key goes through stdin.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sealed"
            path.write_bytes(box)
            result = subprocess.run(
                ["/usr/bin/openssl", "rsautl", "-decrypt", "-oaep",
                 "-inkey", "/dev/stdin", "-in", str(path)],
                input=private, capture_output=True, timeout=10, check=True)
        token = result.stdout.decode("ascii")
        if not TOKEN.fullmatch(token):
            raise ValueError()
        return token
    except (ValueError, OSError, subprocess.SubprocessError):
        raise TrainerError("Invalid pairing code. Start Connect JFZ Kanji again.") from None


def account(folder):
    return hashlib.sha256(folder.encode("utf-8")).hexdigest()


def upload(records, token):
    match = TOKEN.fullmatch(token)
    if not match:
        raise TrainerError("Connect JFZ Kanji again on this Mac.")
    site, key = match.groups()
    missing = set()
    added = 0
    for start in range(0, len(records), BATCH):
        try:
            # Never follow a sign-in redirect or forward credentials to another host.
            response = requests.post(
                SITE + "/api/anki/sync", json={"format": 1, "events": records[start:start + BATCH]},
                headers={"OAI-Sites-Authorization": "Bearer " + site, "X-JFZ-Upload-Key": key},
                allow_redirects=False, timeout=(5, 15))
            if response.status_code in (401, 403) or 300 <= response.status_code < 400:
                raise TrainerError("Desktop access expired. Choose Connect JFZ Kanji again.")
            if response.status_code != 200:
                raise TrainerError(f"JFZ Kanji returned HTTP {response.status_code}. Retry after syncing.")
            result = response.json()
            if result.get("format") != 1 or not isinstance(result.get("added"), int):
                raise TrainerError("Unexpected response from JFZ Kanji. Check the connection.")
            added += result["added"]
            missing.update(result["missing"])
        except (requests.RequestException, ValueError, TypeError, AttributeError, KeyError):
            raise TrainerError("JFZ Kanji could not confirm the upload. The next sync will retry.") from None
    return added, len(missing)
