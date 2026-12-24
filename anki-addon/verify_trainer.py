"""Disposable tests for JFZ Desktop review uploads. Never uses Keychain or the network."""
import base64
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch, Mock

from anki.collection import Collection
from jfz_furigana import trainer as t

with tempfile.TemporaryDirectory() as root:
    col = Collection(str(Path(root) / "collection.anki2"))
    model = col.models.new("JFZ Kanji")
    for field in ("Front", "Back"):
        col.models.add_field(model, col.models.new_field(field))
    for template in ("Recognition", "Reverse"):
        tmpl = col.models.new_template(template)
        tmpl["qfmt"], tmpl["afmt"] = (("{{Front}}", "{{Back}}") if template == "Recognition"
                                      else ("{{Back}}", "{{Front}}"))
        col.models.add_template(model, tmpl)
    col.models.add(model)
    for i, (glyph, deck) in enumerate([("一", "JFZ Kanji::10 High"), ("食", "JFZ Kanji"),
                                        ("二", "JFZ Kanji Reversed"), ("三", "Other")]):
        note = col.new_note(model)
        note["Front"] = f'<img src="jfz-kanji-{ord(glyph):05x}.svg">'
        note["Back"] = "private content"
        col.add_note(note, col.decks.id(deck))
        for card in note.cards():
            col.db.execute("insert into revlog values (?,?,?,?,?,?,?,?,?)",
                           1700000000000 + 10*i + card.ord, card.id, -1, 1, 1, 0, 0, 5000, 1)
    col.db.execute("insert into revlog values (?,?,?,?,?,?,?,?,?)",
                   1700000000999, note.cards()[0].id, -1, 0, 1, 0, 0, 0, 4)
    # A mature card due tomorrow and a short-interval card due on the same day.
    for cid, days in col.db.all("select cid, case id when 1700000000000 then 60 else 2 end "
                                "from revlog where id in (1700000000000,1700000000010)"):
        col.db.execute("update cards set ivl=?,due=?,type=2,queue=2 where id=?", days, col.sched.today+1, cid)
    col.db.execute("insert into revlog select 1699999999000,cid,-1,3,7,0,0,5000,1 "
                   "from revlog where id=1700000000000")
    before = col.db.all("select * from cards")
    rows = t.events(col)
    assert rows == [[1699999999000, "一", 3, 1], [1700000000000, "一", 1, 1, 60],
                    [1700000000010, "食", 1, 1, 2]], rows
    assert before == col.db.all("select * from cards")
    col.close()

with tempfile.TemporaryDirectory() as root:
    private, request = t.pairing_request()
    pub = Path(root) / "public"
    pub.write_bytes(base64.b64decode(request))
    assert len(request) == 392
    sample = "JFZ1." + "a"*43 + "." + "b"*64
    encrypted = subprocess.run(["/usr/bin/openssl", "rsautl", "-encrypt", "-oaep",
                                "-pubin", "-inkey", str(pub), "-keyform", "DER"],
                               input=sample.encode(), capture_output=True, check=True).stdout
    assert t.open_code(private, base64.b64encode(encrypted)) == sample
    try:
        t.open_code(private, "wrong")
        raise AssertionError("Invalid pairing accepted")
    except t.TrainerError:
        pass

with patch.object(t.requests, "post") as post:
    response = Mock(status_code=200)
    response.json.return_value = {"format": 1, "added": 1, "missing": []}
    post.return_value = response
    with patch.object(t, "BATCH", 1):
        assert t.upload(rows, sample) == (len(rows), 0)
    assert post.call_count == len(rows)
    for i, call in enumerate(post.call_args_list):
        assert call.args == (t.SITE + "/api/anki/sync",)
        assert call.kwargs["allow_redirects"] is False
        assert call.kwargs["json"] == {"format": 1, "events": [rows[i]]}
        assert call.kwargs["headers"]["X-JFZ-Upload-Key"] == "b"*64
    for status in (301, 401, 403, 429, 500):
        response.status_code = status
        try:
            t.upload(rows, sample)
            raise AssertionError("Non-success response was accepted")
        except t.TrainerError as e:
            assert sample not in str(e)
print("PASS: real Anki DB, exact deck/direction, no card changes, pairing, paging, upload failures")
