"""Set up note types and derive display fields using Anki collection APIs."""

import re
from copy import deepcopy
from dataclasses import dataclass, field

from anki.collection import OpChanges
from anki.consts import CARD_TYPE_REV

from .ruby import hide_furigana, is_kanji, study_back

VOCAB_MODEL = "JFZ Vocab"
KANJI_MODEL = "JFZ Kanji"
VOCAB_DECK = "Japanese From Zero"
KANJI_DECK = "Japanese From Zero Kanji"
SVG_SOURCE = re.compile(r"<img\b[^>]*\bsrc\s*=\s*['\"]jfz-kanji-([0-9a-f]{5,6})\.svg['\"]", re.I)


@dataclass
class RefreshResult:
    changes: OpChanges = field(default_factory=OpChanges)
    updated: int = 0
    ready: bool = False


def field_references(name):
    return re.compile(r"\{\{\s*((?:[\w-]+:)*)" + re.escape(name) + r"\s*\}\}")


def display_field(template, source, derived):
    def replace(match):
        display = "{{" + match[1] + derived + "}}"
        return (f"{{{{#{derived}}}}}{display}{{{{/{derived}}}}}"
                f"{{{{^{derived}}}}}{match[0]}{{{{/{derived}}}}}")

    return field_references(source).sub(replace, template)


def prepare_notetype(col, name, source, derived):
    original = col.models.by_name(name)
    if original is None or not {"Front", "Back"} <= {f["name"] for f in original["flds"]}:
        raise ValueError(f"Import your {name} notes before setting up JFZ Furigana.")
    model = deepcopy(original)
    if derived not in {f["name"] for f in model["flds"]}:
        col.models.add_field(model, col.models.new_field(derived))
    modified_side = "qfmt" if name == VOCAB_MODEL else "afmt"
    for template in model["tmpls"]:
        original_side = template[modified_side]
        if "{{#" + derived + "}}" in original_side:
            continue
        updated_side = display_field(original_side, source, derived)
        if updated_side == original_side:
            continue
        template[modified_side] = updated_side
        if name == VOCAB_MODEL:
            # Use the original question HTML on the answer so complete ruby is visible.
            answer = template["afmt"]
            front_side = field_references("FrontSide")
            if front_side.search(answer):
                template["afmt"] = front_side.sub(lambda _: original_side, answer)
            elif not field_references("Front").search(answer):
                template["afmt"] = "<div>{{Front}}</div>\n" + answer
    if not any("{{#" + derived + "}}" in t[modified_side] for t in model["tmpls"]):
        raise ValueError(f"No {source} field reference found in the {name} card template.")
    return model if model != original else None


def setup_and_refresh(col):
    models = (
        prepare_notetype(col, VOCAB_MODEL, "Front", "StudyFront"),
        prepare_notetype(col, KANJI_MODEL, "Back", "StudyBack"),
    )
    changes = OpChanges()
    for model in models:
        if model is not None:
            changes.MergeFrom(col.models.update_dict(model))
    result = refresh(col)
    result.changes.MergeFrom(changes)
    return result


def search_scope(model, deck):
    return f'note:"{model}" deck:"{deck}"'


def kanji_character(front):
    match = SVG_SOURCE.search(front)
    if match:
        codepoint = int(match[1], 16)
        if codepoint <= 0x10FFFF:
            character = chr(codepoint)
            if is_kanji(character):
                return character
    return None


def learned_kanji(col):
    learned = set()
    query = search_scope(KANJI_MODEL, KANJI_DECK) + " is:review"
    for card_id in col.find_cards(query):
        card = col.get_card(card_id)
        # is:review also matches relearning. Card type records the actual state.
        if card.type == CARD_TYPE_REV:
            character = kanji_character(col.get_note(card.nid)["Front"])
            if character:
                learned.add(character)
    return learned


def refresh(col, undo_step=0):
    targets = (
        (VOCAB_MODEL, VOCAB_DECK, "Front", "StudyFront", hide_furigana),
        (KANJI_MODEL, KANJI_DECK, "Back", "StudyBack", study_back),
    )
    configured = []
    for model, deck, source, derived, transform in targets:
        note_type = col.models.by_name(model)
        if note_type and {source, derived} <= {f["name"] for f in note_type["flds"]}:
            configured.append((search_scope(model, deck), source, derived, transform))
    result = RefreshResult(ready=len(configured) == len(targets))
    if not result.ready:
        return result

    learned = learned_kanji(col)
    changed_notes = []
    for query, source, derived, transform in configured:
        for note_id in col.find_notes(query):
            note = col.get_note(note_id)
            display = transform(note[source], learned)
            if note[derived] != display:
                note[derived] = display
                changed_notes.append(note)

    if changed_notes:
        # A review or import and its display updates undo together when still last.
        if not undo_step or col.undo_status().last_step != undo_step:
            undo_step = col.add_custom_undo_entry("Refresh JFZ furigana")
        col.update_notes(changed_notes)
        result.changes = col.merge_undo_entries(undo_step)
        result.updated = len(changed_notes)
    return result
