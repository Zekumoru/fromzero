# Legacy Anki UI playbook

Only for a live Anki operation explicitly requested by the user.

The TSV preamble can cause Anki to create the deck automatically; creating it separately is usually unnecessary. In the tested macOS Anki version, use `File > Import...` because the bottom `Import File` and `Create Deck` controls can open dialogs that are poorly exposed to accessibility automation.

In the file picker, `Command+Shift+G` can navigate directly to the absolute TSV path.

Use this sequence for repeatable imports and updates:

1. If Anki's Browse window is open, close only that window to return to the main window. Do not edit notes individually when a TSV update can do the job.
2. Open Import with `Command+Shift+I`. This was more reliable than clicking the bottom `Import File` control.
3. In the macOS file chooser, press `Command+Shift+G` immediately. Set the path field to the absolute TSV path, such as `/Users/zekumoru/fromzero/vocabs/jfz1-lesson-a.tsv`, and press Return.
4. Returning from `Go to Folder` selects the file. Fetch fresh UI state, verify that the intended TSV row is selected and that the `Open` button is enabled, then click `Open`.
5. In Anki's import screen, scroll down to `Field mapping`. Verify the mappings using the [vocabulary import checklist](../SKILL.md#anki-import-procedure) every time (for kanji TSVs, use the four-column mapping in [jfz-kanji](../../jfz-kanji/SKILL.md)); do not assume the previous mapping persisted.
6. Confirm the existing-note update and match-scope settings in the linked checklist before re-importing corrected material.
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
