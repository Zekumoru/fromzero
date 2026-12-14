"""Set up note types and derive display fields using Anki collection APIs."""

import re
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from html import escape

from anki.collection import OpChanges
from anki.consts import CARD_TYPE_REV, CARD_TYPE_RELEARNING

from .ruby import (
    KANJI_CSS, context_line, hide_furigana, is_kanji, reversed_back, study_back, vocabulary_back,
)
from .words import WORD_CSS, animated_word, constituents, meaning, written_text

VOCAB_MODEL = "JFZ Vocab"
KANJI_MODEL = "JFZ Kanji"
VOCAB_DECK = "JFZ Vocab"
KANJI_DECK = "JFZ Kanji"
SVG_SOURCE = re.compile(r"<img\b[^>]*\bsrc\s*=\s*['\"]jfz-kanji-([0-9a-f]{5,6})\.svg['\"]", re.I)


@dataclass
class RefreshResult:
    changes: OpChanges = field(default_factory=OpChanges)
    updated: int = 0
    ready: bool = False
    generated: dict = field(default_factory=dict)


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
        raise ValueError(f"Import your {name} notes before setting up JFZ Study Companion.")
    model = deepcopy(original)
    if derived not in {f["name"] for f in model["flds"]}:
        col.models.add_field(model, col.models.new_field(derived))
    modified_side = "qfmt" if name == VOCAB_MODEL else "afmt"
    for template in model["tmpls"][:1]:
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
    if name == VOCAB_MODEL:
        template = model["tmpls"][0]
        # Undo 2.1.1/2.1.2's audio removal/reference replacement. Restore the
        # original question block, including its audio position, on the answer.
        question = template["qfmt"].replace(
            display_field("{{Front}}", "Front", "StudyFront"), "{{Front}}",
        )
        answer = template["afmt"].replace("{{#Audio}}[anki:play:q:0]{{/Audio}}", "")
        audio = field_references("Audio")
        if audio.search(question) and not audio.search(answer):
            answer = answer.replace(audio.sub("", question), question, 1)
        template["afmt"] = answer
    if not any("{{#" + derived + "}}" in t[modified_side] for t in model["tmpls"]):
        raise ValueError(f"No {source} field reference found in the {name} card template.")
    return model if model != original else None


DECKS = (VOCAB_DECK, "JFZ Vocab Reversed", KANJI_DECK, "JFZ Kanji Reversed",
         "JFZ Kanji Words", "JFZ Kanji Words Reversed")
PRIORITIES = {"very-high": "05 Very High", "high": "10 High",
              "medium": "20 Medium", "low": "30 Low"}
FIELDS = ("JFZLearned", "JFZMeaning")
VOCAB_FIELDS = ("JFZWordsFront", "JFZWordsReady", "JFZWordsLearned", "JFZWordsBack", "JFZWordsText", "StudyBack", "JFZReverseBack", "JFZWordsReverseBack")


def extra_templates(name, audio):
    if name == KANJI_MODEL:
        return [("JFZ Kanji Reversed", "{{#JFZLearned}}{{JFZMeaning}}{{/JFZLearned}}",
                 "{{FrontSide}}<hr id=answer><div>{{Front}}</div>"
                 "{{#JFZReverseBack}}<br>{{JFZReverseBack}}{{/JFZReverseBack}}")]
    return [
        ("JFZ Vocab Reversed", "{{#JFZLearned}}{{JFZMeaning}}{{/JFZLearned}}",
         "{{FrontSide}}<hr id=answer><b>Japanese:</b> " + audio +
         " {{Front}}{{#JFZReverseBack}}<br>{{JFZReverseBack}}{{/JFZReverseBack}}"),
        ("JFZ Kanji Words", "{{#JFZWordsReady}}{{JFZWordsFront}}{{/JFZWordsReady}}",
         audio + " {{JFZWordsFront}}<hr id=answer>{{JFZWordsBack}}"),
        ("JFZ Kanji Words Reversed", "{{#JFZWordsLearned}}{{JFZMeaning}}{{/JFZWordsLearned}}",
         "{{FrontSide}}<hr id=answer><div>{{JFZWordsFront}}</div>"
         "<b>Japanese:</b> " + audio +
         " {{Front}}{{#JFZWordsReverseBack}}<br>{{JFZWordsReverseBack}}{{/JFZWordsReverseBack}}"),
    ]


def setup_and_refresh(col):
    # Validate both models before making schema or deck changes.
    prepared = []
    for name, source, derived in ((VOCAB_MODEL, "Front", "StudyFront"),
                                  (KANJI_MODEL, "Back", "StudyBack")):
        model = prepare_notetype(col, name, source, derived) or deepcopy(col.models.by_name(name))
        for field_name in FIELDS + (VOCAB_FIELDS if name == VOCAB_MODEL else ('JFZReverseBack',)):
            if field_name not in {f["name"] for f in model["flds"]}:
                col.models.add_field(model, col.models.new_field(field_name))
        audio = "{{Audio}}" if "Audio" in {f["name"] for f in model["flds"]} else ""
        templates = extra_templates(name, audio)
        expected = [t[0] for t in templates]
        if [t["name"] for t in model["tmpls"][1:]] not in ([], expected):
            raise ValueError(f"{name} has additional custom card types. Setup stopped to preserve them.")
        if len(model["tmpls"]) == 1:
            for title, question, answer in templates:
                template = col.models.new_template(title)
                template.update(qfmt=question, afmt=answer)
                col.models.add_template(model, template)
        # Refresh the managed answers in place, retaining template/card identities.
        for template, (_, _, answer) in zip(model['tmpls'][1:], templates):
            template['afmt'] = answer
        if name == VOCAB_MODEL:
            # Patch Back references in place, retaining existing card/template IDs,
            # styling and custom answer content. Words cards use JFZWordsBack.
            for template in model['tmpls']:
                if '{{#StudyBack}}' not in template['afmt']:
                    template['afmt'] = display_field(template['afmt'], 'Back', 'StudyBack')
            if '/* JFZ animated words:' not in model['css']:
                model['css'] += WORD_CSS
        elif '/* JFZ contextual meanings */' not in model['css']:
            model['css'] += KANJI_CSS
        prepared.append(model)
    for old, new in (("Japanese From Zero", VOCAB_DECK), ("Japanese From Zero Kanji", KANJI_DECK)):
        if col.decks.id(old, create=False) and col.decks.id(new, create=False):
            raise ValueError(f"Both {old} and {new} exist. Resolve the duplicate parent decks before Setup.")
    undo = col.add_custom_undo_entry("Set up JFZ Study Companion")
    changes = OpChanges()
    for old, new in (("Japanese From Zero", VOCAB_DECK), ("Japanese From Zero Kanji", KANJI_DECK)):
        old_id = col.decks.id(old, create=False)
        if old_id:
            changes.MergeFrom(col.decks.rename(old_id, new))
    for deck in DECKS:
        col.decks.id(deck)
        for priority, suffix in PRIORITIES.items():
            if priority != 'very-high' or deck in (KANJI_DECK, 'JFZ Kanji Reversed'):
                col.decks.id(f"{deck}::{suffix}")
    for model in prepared:
        if model != col.models.by_name(model['name']):
            changes.MergeFrom(col.models.update_dict(model))
    media = Path(__file__).parent / 'media'
    for path in media.glob('*.svg'):
        col.media.write_data(path.name, path.read_bytes())
    result = refresh(col, undo)
    result.changes.MergeFrom(changes)
    result.changes.MergeFrom(col.merge_undo_entries(undo))
    return result


def kanji_character(front):
    match = SVG_SOURCE.search(front)
    if match:
        codepoint = int(match[1], 16)
        if codepoint <= 0x10FFFF:
            character = chr(codepoint)
            if is_kanji(character):
                return character
    return None


def kanji_displays(source, learned):
    """Return the English prompt and both answers from the same source Back."""
    sections = re.split(r"<br\s*/?>\s*<b>Dictionary:</b>\s*", source, maxsplit=1, flags=re.I)
    if len(sections) == 1:
        # Previously imported cards may be reviewed before the new TSV arrives.
        display = study_back(source, learned)
        return meaning(source), display, reversed_back(display)
    contexts, reference = sections
    dictionary, readings = re.split(r"<br\s*/?>", reference, maxsplit=1, flags=re.I)
    heading, *lines = re.split(r"<br\s*/?>", contexts, flags=re.I)
    rows = "".join(context_line(line, learned) for line in lines)
    shared = heading + rows
    return dictionary, shared + "<b>Dictionary:</b> " + reference, shared + readings


def has_learned(card, reviewed):
    return card is not None and (card.type in (CARD_TYPE_REV, CARD_TYPE_RELEARNING)
                                 or card.id in reviewed)


def refresh(col, undo_step=0):
    result = RefreshResult(generated={deck: 0 for deck in DECKS})
    for name, fields in ((VOCAB_MODEL, FIELDS + VOCAB_FIELDS + ('StudyFront',)),
                         (KANJI_MODEL, FIELDS + ('StudyBack', 'JFZReverseBack'))):
        model = col.models.by_name(name)
        if not model or not set(fields) <= {f['name'] for f in model['flds']}:
            return result
    result.ready = True
    # A queued refresh must not absorb edits made after its triggering review.
    if undo_step and col.undo_status().last_step != undo_step:
        undo_step = 0
    # Review/relearning log entries prove past graduation, including progress synced
    # while Desktop was closed. Learning answers alone do not prove graduation.
    reviewed = set(col.db.list('select distinct cid from revlog where type in (1, 2)'))
    notes = [(name, col.get_note(nid)) for name in (KANJI_MODEL, VOCAB_MODEL)
             for nid in col.find_notes(f'note:"{name}"')]
    before = {note.id: tuple(note.fields) for _, note in notes}
    cards = {note.id: {card.ord: card for card in note.cards()} for _, note in notes}
    before_cards = {card.id for group in cards.values() for card in group.values()}
    for name, note in notes:
        if has_learned(cards[note.id].get(0), reviewed):
            note['JFZLearned'] = '1'
        if name == VOCAB_MODEL and has_learned(cards[note.id].get(2), reviewed):
            note['JFZWordsLearned'] = '1'
    learned = {char for name, note in notes if name == KANJI_MODEL and note['JFZLearned']
               and (char := kanji_character(note['Front']))}
    media_names = {p.name for p in Path(col.media.dir()).glob('*.svg')}
    for name, note in notes:
        if name == KANJI_MODEL:
            note['JFZMeaning'], note['StudyBack'], note['JFZReverseBack'] = kanji_displays(
                note['Back'], learned,
            )
        else:
            note['JFZMeaning'] = meaning(note['Back'])
            note['StudyFront'] = hide_furigana(note['Front'], learned)
            note['StudyBack'] = vocabulary_back(note['Back'], learned)
            note['JFZReverseBack'] = reversed_back(note['StudyBack'])
            text = written_text(note['Front'])
            kanji = constituents(text)
            note['JFZWordsText'] = escape(text)
            note['JFZWordsBack'] = vocabulary_back(
                note['Back'], learned, constituents(written_text(note['Back'])),
            )
            note['JFZWordsReverseBack'] = reversed_back(note['JFZWordsBack'])
            if note['JFZLearned'] and kanji and kanji <= learned:
                note['JFZWordsReady'] = '1'
            # Always derive from the source, including subsequent TSV corrections.
            note['JFZWordsFront'] = animated_word(text, media_names) if kanji else ''
    changed = [note for _, note in notes if tuple(note.fields) != before[note.id]]
    if changed:
        if not undo_step or col.undo_status().last_step != undo_step:
            undo_step = col.add_custom_undo_entry('Refresh JFZ Study Companion')
        result.changes.MergeFrom(col.update_notes(changed))
        result.updated = len(changed)
    moves = []
    for name, note in notes:
        destinations = {1: 'JFZ Kanji Reversed'} if name == KANJI_MODEL else {
            1: 'JFZ Vocab Reversed', 2: 'JFZ Kanji Words', 3: 'JFZ Kanji Words Reversed'}
        priority = next((p for p in PRIORITIES if f'priority::{p}' in note.tags), 'high')
        for card in note.cards():
            if card.ord not in destinations:
                continue  # Original cards retain their IDs, scheduling, and deck assignments.
            deck = destinations[card.ord]
            suffix = PRIORITIES[priority if name == KANJI_MODEL or priority != 'very-high' else 'high']
            destination = col.decks.id(f'{deck}::{suffix}')
            if card.id not in before_cards:
                result.generated[deck] += 1
            # A filtered card's real home is odid. Leave the filtered assignment intact.
            if card.odid:
                if card.odid != destination:
                    card.odid = destination
                    moves.append(card)
            elif card.did != destination:
                card.did = destination
                moves.append(card)
    if moves:
        if not undo_step:
            undo_step = col.add_custom_undo_entry('Route JFZ Study Companion cards')
        result.changes.MergeFrom(col.update_cards(moves))
    # A no-op refresh must not inherit its triggering review/import's changes.
    # Those flags describe Anki's operation, not work performed by this add-on.
    if undo_step and (changed or moves):
        result.changes.MergeFrom(col.merge_undo_entries(undo_step))
    return result
