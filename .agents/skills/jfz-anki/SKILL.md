---
name: jfz-anki
description: >-
  Maintain JFZ Study Companion, its shared source notes and six derived card directions, progressive furigana, TSV import mappings, preservation and verification. Use for explicitly requested Anki operations, migrations, template/add-on changes and maintenance, not automatic live imports.
---

## Six-deck add-on workflow

JFZ Study Companion is installed and active; see [its README](../../../anki-addon/README.md). Learned status persists through Relearning. Kanji Words requires learned vocabulary AND all original constituent kanji; kana-only notes qualify for Vocab Reversed only. Use matching animated kanji/kana cells on Kanji Words and on the answer of Kanji Words Reversed. Reverse fronts show only the English prompt for their direction. Preserve source data, IDs, scheduling, Audio and TSV mappings; leave add-on fields unmapped. Inherit source priorities; the user sets daily limits.

For **JFZ Vocab Reversed** and **JFZ Kanji Words Reversed**, keep the English question above the answer divider. On Kanji Words Reversed only, place the individually replayable animated word (`JFZWordsFront`) on its own line immediately below the divider without a heading. On both answers, then show **Japanese: [play button] [original Front]**, preserving the original Front HTML, complete ruby furigana and all existing alternative readings. Follow with the existing Deconstruction, Usage, Lesson, Priority and other answer sections. Omit the separate Reading and duplicate Meaning rows from these displays only; do not append pronunciation explanations or notes. Preserve each direction's existing furigana behavior in the remaining answer details. The original source fields remain intact. `JFZReverseBack` and `JFZWordsReverseBack` hold the respective remaining answer details, are regenerated during Refresh/import updates, and stay unmapped during TSV import.

For **JFZ Kanji**, show the original animated SVG and the source sections in the order defined by `jfz-kanji`. For **JFZ Kanji Reversed**, derive `JFZMeaning` solely from the English Dictionary section. Retain that prompt above the divider. Below it show the same animated SVG and contextual Meaning entries, Kun'yomi, On'yomi, Lesson and Priority. Omit only the duplicate Dictionary via `JFZReverseBack`. No audio. Preserve old single-gloss prompts until the user imports the contextual TSV.

On both individual kanji answers, show all curated examples regardless of vocabulary graduation. Each example starts with normal learned-kanji furigana hiding, retaining shared ruby until all its characters are learned. Make the whole line independently tappable when furigana is hidden. Swap in the fully annotated line in place and tap again to restore the progressive version. Allow simultaneous reveals and reset on a fresh card display. Keep toggles local to the rendered answer, with no writes to notes or progress. No separate Readings list, Original readings disclosure or global button on contextual cards. Preserve all four vocabulary-derived layouts.

On **JFZ Kanji Words answers**, place the existing audio immediately before the unchanged animated word rather than after Priority; keep its question and English answer details unchanged. Original JFZ Vocab and JFZ Kanji layouts retain their Meaning sections.

## Anki import procedure

The user handles installation, Setup, imports, deck moves and sync. Codex prepares and verifies repository files; updating cards or the add-on does not authorize live Anki operations.

When existing kanji cards need moving after import, provide one pasteable Anki Browse query in a code block per destination deck, matching only the affected notes by their stable SVG filenames in `Front`. Name the destination deck for each query. The user can select the results and use **Cards → Change Deck** while preserving scheduling. See the [kanji import guide](../../../kanji/README.md#import-into-anki) for the query format.

When handing off the first TSV after the user resumes this workflow, or whenever the user says they have forgotten the process, include a concise manual import reminder with the exact generated file path. After that, do not repeat the full instructions on every run unless requested.

Use the original vocabulary priority hierarchy defined in `jfz-vocabulary`; the six-deck add-on README defines the other parents.

The user manages presets and daily limits. Only inspect or change them when explicitly asked. For requested configuration, use `New Card Gather Order: Deck` and `New Card Sort Order: Order gathered`; `Card type, then order gathered` is equivalent within each logical deck. Apply daily allowances at the parent, with subdeck allowances high enough not to constrain gathering. High cards are gathered before Medium and Low; reviews and learning cards remain scheduler-driven.

Historical only: the shared `Default` preset previously used Deck gathering, `Card type, then order gathered`, sequential insertion and 20 new cards/day, and also served the Italian deck. Do not assume these are current settings or recheck automatically. Preserve unrelated/shared settings when making explicitly requested changes.

The TSV preamble can create the destination deck automatically; the user normally does not need to create it separately.

For the user's manual vocabulary import, the checklist is:

- Separator is `Tab`.
- `Allow HTML in fields` is enabled.
- Note type is `JFZ Vocab` with `Front`, `Back`, `TTS`, and `Audio` fields.
- Column 5 is recognized as the per-note deck destination, routing cards to the appropriate priority subdeck.
- `Front` maps to column 1 (`Front`).
- `Back` maps to column 2 (`Back`).
- `TTS` maps to column 3 (`TTS`).
- `Tags` maps to column 4 (`Tags`).
- `Audio` is unmapped (`Nothing`); do not map a blank column to it.
- All add-on-managed fields are unmapped; `Existing notes` is `Update` and `Match scope` is `Note type` when re-importing corrected material.

The `#columns` directive labels columns but did not automatically produce the correct Back/Tags mapping in the tested Anki version. Always inspect Front/Back/TTS/Tags/Deck mapping and confirm Audio is unmapped before pressing Import.

The user verifies the import summary and deck's new-card count after importing. Do not open Anki to perform these checks or sync as part of the repository handoff.

Changing a TSV's first field makes Anki treat it as a new note. Preserve stable Front identifiers for updates; a separately requested identity-preserving migration is required when they must change. Do not delete/recreate cards to apply ordinary corrections.

Use the [legacy UI playbook](references/anki-ui.md) only for an explicitly requested live Anki operation.

## Compound deconstruction display contract

The vocabulary skill owns the linguistic and source-HTML rules. Study Companion derives displays from the stored Deconstruction section; it never synthesizes independent explanations.

- The section appears only on the answers of JFZ Vocab, JFZ Vocab Reversed, JFZ Kanji Words and JFZ Kanji Words Reversed. The individual-kanji directions do not display a compound deconstruction.
- The original fully annotated source `Back` stays intact. Apply progressive furigana to every deconstruction line, including the individual-kanji meanings and any additional compound-level grouping. Meaning segmentation does not determine pronunciation segmentation: split ruby readings disappear independently; a shared reading over several characters' individual meanings disappears only when all kanji in that annotation are learned. Use the existing persistent learned status, including Relearning, and preserve pronunciation and display behavior outside this section except for the reversed layouts specified above. The vocabulary skill owns the format and linguistic rules for both levels.
- Vocabulary-derived reverse questions contain only the original English Meaning. The bold `Deconstruction:` label is a separate boundary, never part of Meaning or any question.
- The five-column source TSV format remains unchanged. Any add-on-managed display fields are derived from source data, stay unmapped during TSV import and work on mobile/AnkiWeb after authorized sync. Do not rely solely on a desktop reviewer hook for progressive furigana. Preserve existing note/card identities, scheduling, audio, learned flags and priority routing; no duplicate source or derived notes.

## Maintenance and verification

For changes affecting the add-on, use its disposable-collection verification suite (`anki-addon/verify.py`, with the backend command in the [README](../../../anki-addon/README.md)). Test both individual kanji directions, dictionary-only prompts, one to five contextual lines, independent toggles, migration and repeated imports. Maintain regression coverage for eligible compounds, mixed kana/kanji, notes without deconstruction, unlearned/partly learned/fully learned constituents, grouped ruby, persistent Relearning, all four vocabulary answers, absence of deconstruction on questions, unchanged source fields and audio, stable note/card IDs and scheduling, correct mappings, and repeat import/refresh without duplicates. Rebuild the distributable add-on archive when implementation changes.

Schema and template upgrades must preserve identities and be repeatable; document any full-sync requirement. Validate source corrections and upgrades in disposable collections, then give the user the necessary backup, sync, import, Setup and Refresh instructions. Do not perform live steps unless explicitly requested or reset/recreate cards to apply source corrections.

## Historical implementation notes

The first test export, `vocabs/jfz1-lesson-a.tsv`, imported 18 notes into the legacy `Japanese From Zero` deck before migration to `JFZ Vocab`. The test validated the lesson-inspection, selection, tagging, TSV, automatic deck creation and import workflow. Reading, meaning, lesson and priority share the HTML Back, so they are not independently searchable fields; separating them into source fields would require changing the note type and migrating existing notes. Keep the existing source schema. Do not copy or download lesson audio unless the user explicitly requests it and usage is permitted.
