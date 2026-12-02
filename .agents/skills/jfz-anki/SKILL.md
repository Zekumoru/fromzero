---
name: jfz-anki
description: >-
  Maintain JFZ Study Companion, its shared source notes and six derived card directions, progressive furigana, TSV import mappings, preservation and verification. Use for explicitly requested Anki operations, migrations, template/add-on changes and maintenance, not automatic live imports.
---

## Six-deck add-on workflow

JFZ Study Companion is installed and active; see [its README](../../../anki-addon/README.md). Learned status persists through Relearning. Kanji Words requires learned vocabulary AND all original constituent kanji; kana-only notes qualify for Vocab Reversed only. Matching animated kanji/kana cells belong only on non-reversed Kanji Words. Reverse fronts show English Meaning only. Preserve source data, IDs, scheduling, Audio and TSV mappings; leave add-on fields unmapped. Inherit source priorities; the user sets daily limits.

## Anki import procedure

The user prefers to handle Anki imports manually because automating the Anki UI has been tedious and unreliable. Completing a normal JFZ lesson process means delivering the validated TSV file, not opening or changing Anki. Use Computer Use with Anki only when the user explicitly requests that Codex perform the import or another Anki operation.

When existing kanji cards need moving after import, provide one pasteable Anki Browse query in a code block per destination deck, matching only the affected notes by their stable SVG filenames in `Front`. Name the destination deck for each query. The user can select the results and use **Cards → Change Deck** while preserving scheduling. See the [kanji import guide](../../../kanji/README.md#import-into-anki) for the query format.

When handing off the first TSV after the user resumes this workflow, or whenever the user says they have forgotten the process, include a concise manual import reminder with the exact generated file path. After that, do not repeat the full instructions on every run unless requested.

Use the original vocabulary priority hierarchy defined in `jfz-vocabulary`; the six-deck add-on README defines the other parents.

Configure the parent deck with `New Card Gather Order: Deck`. Use `New Card Sort Order: Order gathered`; the tested `Card type, then order gathered` setting is equivalent within each logical deck, whose cards share one card type. Set the parent's `New cards/day` to the user's desired total daily allowance. Set each priority subdeck's own new-card allowance high enough not to constrain gathering. When studying the parent, Anki exhausts available High cards first, then fills the remaining daily allowance from Medium, then Low. Due reviews and learning cards remain scheduler-driven across all subdecks.

Previously verified Anki state (recheck locally before changing settings): the shared `Default` preset already uses `Deck` gathering, `Card type, then order gathered`, sequential insertion, and a 20-card daily new limit. This works for the present priority hierarchy. The preset is also used by the user's unrelated Italian deck, so do not modify this shared preset merely to rename the equivalent sort choice or change the JFZ daily limit. If JFZ later needs different settings, create/clone a dedicated JFZ preset and apply it deliberately to the parent and relevant subdecks.

The TSV preamble can cause Anki to create the deck automatically; creating it separately is usually unnecessary. In the tested macOS Anki version, use `File > Import...` because the bottom `Import File` and `Create Deck` controls can open dialogs that are poorly exposed to accessibility automation.

In the file picker, `Command+Shift+G` can navigate directly to the absolute TSV path.

Before importing vocabulary TSVs, verify:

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

After import, verify the import summary and visually confirm the deck's new-card count. Do not sync Anki unless the user explicitly requests it, since syncing transmits changes to AnkiWeb.

### Efficient Anki UI playbook

Use this sequence for repeatable imports and updates:

1. If Anki's Browse window is open, close only that window to return to the main window. Do not edit notes individually when a TSV update can do the job.
2. Open Import with `Command+Shift+I`. This was more reliable than clicking the bottom `Import File` control.
3. In the macOS file chooser, press `Command+Shift+G` immediately. Set the path field to the absolute TSV path, such as `/Users/zekumoru/fromzero/vocabs/jfz1-lesson-a.tsv`, and press Return.
4. Returning from `Go to Folder` selects the file. Fetch fresh UI state, verify that the intended TSV row is selected and that the `Open` button is enabled, then click `Open`.
5. In Anki's import screen, scroll down to `Field mapping`. Verify the mappings using the import checklist above every time (for kanji TSVs, use the four-column mapping in `jfz-kanji`); do not assume the previous mapping persisted.
6. Confirm the existing-note update and match-scope settings in that checklist before re-importing corrected material.
7. Import and inspect the results. The accessibility tree may expose only `18 notes found`; use a screenshot when the added/updated/skipped counts are visually present but absent from the tree.
8. Close the result window and verify that the deck did not unexpectedly gain cards after an update. Do not treat the deck list's `New` number as the total collection size: Anki caps that display at the deck's daily new-card limit (20 in the current setup). Use the import summary or Browse note count for total added cards.

Avoid these unreliable paths:

- Do not create the deck separately before importing. The TSV `#deck` directive creates it.
- Do not type a deck name after clicking `Create Deck` unless a visible, freshly inspected text field is present. In testing, text sent to an unexposed modal was interpreted as Anki shortcuts and opened the Add window.
- Do not rely on accessibility clicks against file-list rows when the macOS chooser has horizontally scrolled or stale indices. Prefer `Command+Shift+G` with the absolute file path.
- Do not send `Command+Shift+G` until the actual macOS file chooser is open; otherwise keystrokes and path characters can trigger unrelated Anki shortcuts.
- Do not reuse element indices after any click, scroll, menu opening, or window change. Fetch fresh application state first.
- In a mapping popover, the desired column can be visually or accessibly omitted below the focused column. Use `Down`, then `Return` as needed, and verify the selected column label instead of repeatedly reopening the menu; Tags is now `4: Tags`.
- The main-window `Browse` control can trigger a transient Computer Use `noWindowsAvailable` error during the secondary-window transition. Anki app targeting may also re-raise the main window even when Browse is foreground and the main window was manually minimized. This is a control/accessibility failure, not an Anki database error. Retry a fresh state once. If Browse still cannot remain exposed, do not send blind destructive keystrokes. For an explicitly authorized destructive replacement only, ask the user to search the exact lesson tag, verify the result count, select the affected notes, and delete manually before automating the replacement import through the reliable main-window flow. Otherwise stop and report the blocker; prefer identity-preserving updates.

Changing the first field in a TSV causes Anki to treat the row as a new note instead of an update. When retrofitting mandatory HTML ruby onto already imported fronts, do not simply re-import changed first fields because that creates duplicates. Use a deliberate migration: either edit the existing Anki notes while preserving their identities, or—after warning that scheduling history will be lost—delete and cleanly re-import the affected cards. Ask the user before any destructive delete/replace operation.

## Compound deconstruction compatibility and migration

The vocabulary skill owns the linguistic and source-HTML rules. The add-on must not synthesize independent deconstructions. Implement the rendering of the stored section on answers in JFZ Vocab, JFZ Vocab Reversed, JFZ Kanji Words and JFZ Kanji Words Reversed; the two individual-kanji directions remain unchanged.

- The original fully annotated source `Back` must stay intact. Render a derived answer representation that hides only the new section's furigana when the corresponding original individual-kanji cards have been learned, using the existing persistent learned status (including Relearning). For split ruby, hide a learned constituent independently; for inseparable grouped ruby, hide the reading only when all kanji in that annotation are learned. Reuse the existing ruby parser/learned-set logic. Do not strip ordinary source-answer pronunciation or alter the existing behavior outside the new section.
- The current original and Vocab Reversed templates show raw `Back`, while Kanji Words directions use `JFZWordsBack`. Inspect the current implementation before changing it: its Kanji Words Back hiding must honor the new section's learned-state rule as well. If a separate add-on-managed derived display field or template update is necessary, make an identity-preserving, repeatable upgrade, document whether a full sync is required, and keep it unmapped from the original five-column TSV. Do not add a separate source field/column, recreate notes or require duplicate exports. Derived content should work on mobile/AnkiWeb after authorized sync; do not rely solely on a desktop reviewer hook to hide it.
- Reverse question generation must continue to contain only the original English Meaning. Ensure `Deconstruction:` forms a distinct label boundary in `meaning()` and does not change question text, source Meaning, or readings. No deconstruction belongs on any question side.
- Extend `anki-addon/verify.py` using its disposable collection, covering eligible compounds, mixed kana/kanji, notes without the section, no learned constituents, partly learned and fully learned constituents, whole-word ruby, persistent Relearning, display on all four vocabulary answers, exclusion from questions, original source preservation, unchanged audio/mappings, stable existing note/card IDs and scheduling, and repeat import/refresh without duplicates. Verify on the installed Anki backend using the README command; rebuild the add-on archive if the implementation changes.
- For an existing corpus update, first validate the backfilled source TSVs. Back up the live collection and obtain latest synced progress before any authorized schema/template upgrade or bulk reimport. Match existing notes by stable Front and note type with `Existing notes: Update`; preserve scheduling, learned flags, audio, priorities and existing original deck placement. Import source vocabulary only; refresh the shared derived cards, verify affected note/card counts, review history and answer rendering, and sync only when explicitly authorized. Do not reset or recreate notes/cards or import separate derived deck TSVs.

## Historical implementation notes

The first test export, `vocabs/jfz1-lesson-a.tsv`, imported 18 notes into the legacy `Japanese From Zero` deck before migration to `JFZ Vocab`. The test validated the lesson-inspection, selection, tagging, TSV, automatic deck creation and import workflow. Reading, meaning, lesson and priority share the HTML Back, so they are not independently searchable fields; separating them into source fields would require changing the note type and migrating existing notes. Keep the existing source schema. Do not copy or download lesson audio unless the user explicitly requests it and usage is permitted.
