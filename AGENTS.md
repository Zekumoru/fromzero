# Japanese From Zero Study Workflows

This workspace supports three tasks using the user's subscribed Japanese From Zero (JFZ) lessons: extracting vocabulary for Anki, generating kanji cards from that vocabulary, and creating concise per-lesson grammar references.

## Lesson process trigger

Treat either standalone command `Process start` or `start process` (case-insensitive) as the user's request to run vocabulary extraction, kanji card updates, and the [grammar-summary workflow](#grammar-summary-workflow) for the lesson currently open in Safari. Inspect the relevant instructional sections, including vocabulary subsections nested under Hiragana or Katakana; skip kana-only drills and Quiz sections. Create or update the lesson TSVs and grammar Markdown file, verify the exports, and report the results. The user will import the TSVs into Anki themselves by default.

Do not trigger the workflow when the phrase is merely being discussed, quoted, documented, or used as an example. Start only when the user issues it as an operative command. If the open lesson identity cannot be determined safely from Safari, inspect the visible page/URL before proceeding rather than guessing.

## Grammar-summary workflow

This workflow runs during `Process start` and when the user asks for grammar summaries directly. A grammar-only request does not trigger vocabulary or kanji extraction.

For each requested lettered or numbered lesson:

1. Confirm the course and lesson from the overview or current URL.
2. Inspect `Grammar` and `Q&A` when present. Use these sections for grammar explanations, examples, and exercise patterns.
3. For a grammar-only request, use the lesson overview to locate those sections and skip the other sections. In a full lesson run, the vocabulary workflow can still inspect its own instructional sources. Never use the Lesson Quiz to derive grammar notes or exercise patterns.
4. If the overview lists neither `Grammar` nor `Q&A`, create a short grammar file recording that the lesson has no material in scope and no grammar exercise patterns.
5. Within Grammar and Q&A, capture the taught rules, structures, distinctions, examples, and recurring exercise formats. Observe interactive exercises without answering, submitting, or changing lesson progress.
6. Create or update one Markdown file per lesson at `grammars/jfz<course-number>-lesson-<lesson-id>.md`.

Keep each file brief but complete. For every grammar unit, include its use, structure, essential nuance, and one or two concrete examples from the lesson. End with `Exercise patterns`: describe each recurring prompt format and include one concrete example drawn only from Grammar or Q&A. Do not generate a full exercise set or invent additional questions. If those sections contain no exercises, say so instead of borrowing material from the Lesson Quiz.

Use complete kana rather than JFZ Progressive mixed kana/romaji. Preserve the lesson's meaning and avoid introducing uncertain kanji.

## Kanji card readings

For every vocabulary word selected from a JFZ lesson, check each kanji against the existing cards in `kanji/`. After saving the vocabulary TSV, use `scripts/generate_kanji.py` to create any missing card in its first recorded JFZ lesson. For an existing card, check whether the word supplies a reading that the card does not cover. Add one example for that reading to the existing card, keeping its Front and SVG filename stable.

Keep the first example for each distinct reading explicitly attached to the target kanji in the vocabulary furigana. Add another example only when it covers a new reading. If the source lists alternate readings in one ruby annotation, leave out alternatives already covered on that card.

If the target kanji appears only in compound ruby, keep one example with the original whole-word furigana and meaning. Do not infer a character's reading from an unsplit compound annotation.

When using `--kanji`, include the existing cards from every lesson TSV the run will rewrite, alongside the kanji being created or updated. The generator replaces affected lesson TSVs.

Show KanjiVG's stroke numbers near the start of each stroke, using the original label positions. Keep the numbers visible throughout the animation, including during click-to-replay.

Use transparent SVG backgrounds. Animate each stroke's white center and black outline together so it remains readable in Anki's light and dark modes. When refreshing installed SVGs, replace them under their existing filenames so the cards continue to reference them.

Use the `JFZ Kanji` note type with `Front` and `Back` fields. The kanji TSV uses `#notetype:JFZ Kanji` and four columns in order: `Front`, `Back`, `Tags`, `Deck`.

Order the kanji Back content as Meaning, Kun'yomi, On'yomi, Readings, Lesson, and Priority. Use KANJIDIC2 for the English character gloss, allowing explicit meaning overrides in the generator. Build Readings from JFZ vocabulary examples and their English meanings, using the example selection rules above.

Use KANJIDIC2 for Kun'yomi and On'yomi. Show only the kana supplied by the single kanji. Remove the dictionary dot and any okurigana after it, strip prefix and suffix hyphens, and deduplicate the resulting kana. For 一, display `ひと-, ひと.つ` once as `ひと`.

### Grammar kanji priority

During a full lesson run, assign Very High priority to kanji in verbs and adjectives explicitly taught by the lesson, including entries under New Verbs and New Adjectives, and to kanji in forms explicitly taught as grammar. Verbs and adjectives qualify even when they are not targets of a separate grammar unit. Use the lesson's `grammars/` summary to identify grammar forms, such as the counter `～こ` (個) or the time suffix `はん` (半). Match each taught kana form to its spelling in the vocabulary TSV. Skip characters that only appear in interchangeable examples, not the verbs, adjectives, or grammar forms explicitly taught. Add qualifying characters to `GRAMMAR_KANJI` in `scripts/generate_kanji.py` and export them in their original lesson TSVs with stable Fronts.

These kanji cards use `Priority: very high`, `priority::very-high`, and `JFZ Kanji::05 Very High`. The leading zero sorts this subdeck first with Anki's `Deck` gather order. This priority applies only to `JFZ Kanji`. Other kanji take their highest vocabulary priority. See the [kanji import guide](kanji/README.md#import-into-anki) for moving already imported cards in place.

## Vocabulary extraction objective

When asked to process a JFZ lesson:

1. Use Computer Use to inspect the lesson in the user's existing signed-in Safari session.
2. Read every relevant instructional section of the specified lesson. Expand Hiragana and Katakana sections and check their subsections for actual words or vocabulary tables, including pages such as `Everyday Katakana`. Apply the normal vocabulary selection rules to those words, even when their page is nested under a kana heading. Skip character-only charts, writing drills, and Quiz sections unless explicitly requested. Do not answer exercises or change lesson progress.
3. Extract vocabulary that actually appears within the lesson. Distinguish ordinary vocabulary, grammar/function words, terminology, and proper names.
4. Include useful vocabulary explicitly taught in word tables and examples within the eligible sections. Use priority to express study value. Apply the exclusions and duplicate rules below.
5. Prepare and validate an Anki-compatible UTF-8 TSV file. Do not operate Anki or import the file unless the user explicitly asks for that in the current request.
6. Create or update the lesson grammar file using the [grammar-summary workflow](#grammar-summary-workflow).
7. Check each selected word's kanji, create missing cards, add uncovered readings, and apply [grammar kanji priority](#grammar-kanji-priority) where appropriate.
8. Report the TSV and grammar files, kanji cards and readings created or updated, and any words deliberately excluded.

Never attempt to bypass the subscription, authentication, access controls, or other website restrictions. Work only through the access already available in the user's open browser session.

## Vocabulary selection

Include words that are useful for understanding or producing beginner Japanese. A word may still be included when it is less common if the lesson explicitly teaches it, but assign an appropriate lower priority.

Consider useful vocabulary written in hiragana or katakana, including familiar loanwords taught as vocabulary and words found in subsections under Hiragana or Katakana. Knowing the scripts or recognizing an English loanword does not establish knowledge of the Japanese vocabulary. A kana parent heading or a practice-page title is not grounds to exclude actual vocabulary; distinguish words from isolated character drills.

When JFZ supplies an English translation for a word, phrase, or example, preserve that wording in the exported Meaning and corresponding kanji vocabulary examples. Do not replace, paraphrase, or expand it with your own translation or additional senses. If no translation is supplied, identify that gap before supplying your own meaning. This rule applies to JFZ vocabulary translations; the kanji character Meaning continues to use KANJIDIC2 as specified above.

Before reporting a lesson complete, reconcile every word in the eligible sections' vocabulary tables against the export. In working notes, account for each item as included, already present in a specific lesson TSV, or deliberately excluded with a reason under the selection rules. Verify duplicates against the existing files. Report excluded words and any inaccessible eligible sections. Successful TSV formatting or import checks alone do not establish vocabulary coverage.

### Phrases and component words

When a lesson teaches phrases, preserve a useful fixed expression or reusable conversational pattern as one complete card and tag it `type::phrase`. On the back, preserve the supplied JFZ English translation and, when needed, add a brief usage note. Kanji within phrases must follow the same mandatory HTML ruby-furigana rule as individual vocabulary.

Do not automatically split every phrase into cards for all of its components. Create a separate component-word card only when that word is independently useful, its intended meaning is clear in the lesson, and an equivalent card is not already present. It is acceptable to keep both the complete phrase and an independently valuable word when they teach genuinely different recall.

Do not extract incidental particles, auxiliaries, honorific fragments, or other grammatical pieces merely because they occur inside a phrase. Include them separately only when the lesson explicitly teaches them as grammar or they are foundational items that merit independent study. Do not automatically turn an example sentence into a phrase card when it merely demonstrates another item; save the full sentence only when it is itself presented as a reusable expression or conversational pattern.

Normally exclude:

- Words appearing only inside Quiz sections, unless the user explicitly requests quiz inspection.
- Character-only kana charts and writing drills, unless explicitly requested. Check Hiragana and Katakana subsections for actual vocabulary before excluding their material; apply the usual selection and duplicate rules to any words found there.
- Predictable compound numbers. For a counting lesson, keep the atomic building blocks (normally the primary 0-10 readings plus units such as `ひゃく` and `せん`) and pronunciation exceptions such as `さんびゃく`, `ろっぴゃく`, `はっぴゃく`, `さんぜん`, and `はっせん`. Do not create cards for regular compounds such as `じゅういち`, `にじゅう`, `にひゃく`, or arbitrary practice numbers. Do not include every alternate number reading merely because the lesson lists it; prefer the primary reusable form unless an alternate is independently useful vocabulary.
- Isolated kana used only to demonstrate pronunciation, unless they are also a word taught by the lesson.
- Company names and other proper names used only as sound examples.
- Duplicate surface forms already present in the working collection, unless the new lesson adds a meaning or usage worth preserving.

Keep terminology such as `漢字`, `ふりがな`, and `ローマ字` when it helps the learner use the course. Mark it independently with `type::terminology`; terminology must still receive a normal priority.

The user already reads hiragana and katakana. Do not reproduce JFZ's Progressive mixed kana/romaji forms and do not add romaji as reading support. Convert Progressive spellings to complete kana.

The user prefers the standard kanji spelling on the front of vocabulary cards, even when JFZ displays the word only in kana. When the kanji spelling is unambiguous and normally used, convert the lesson's kana form to that kanji spelling on the Front. Because the user cannot yet read kanji reliably, kanji must **ALWAYS** include furigana using HTML ruby markup, for example `<ruby>本<rt>ほん</rt></ruby>`. Do not use parenthetical fallbacks such as `本（ほん）`, and never place bare kanji on a card front, back, example sentence, or other study-facing text. Every kanji-bearing Front must be audited before import to ensure all kanji are enclosed by `<ruby>...</ruby>` with a corresponding `<rt>` reading. Use a kana-only front when the word is normally written in kana, has no standard kanji form, or the intended kanji is uncertain. Kana-only words need no duplicate reading annotation.

When adding kanji that the current JFZ display shows only in kana, preserve the lesson/source metadata so the card does not imply that JFZ explicitly taught that kanji. If the standard spelling is ambiguous, keep the exact full-kana lesson form rather than guessing a kanji spelling.

## Priority system

Include the entries taught in a `Vocabulary Groups` section and assign them `high` priority, including familiar loanwords. Apply the usual duplicate rule so a word with the same meaning keeps one card.

Every vocabulary note must have exactly one priority:

- `high`: common, broadly reusable, foundational, or directly important to the lesson.
- `medium`: useful but less urgent; familiar international vocabulary; or helpful course terminology.
- `low`: uncommon, narrow, or mainly present as a pronunciation/example word.

Do not use `terminology` as a priority. Type and priority are separate dimensions.

Represent priority both:

- Visibly on the back of the card as `Priority: high|medium|low`.
- As an Anki tag: `priority::high`, `priority::medium`, or `priority::low`.

Use additional hierarchical tags where applicable:

- `jfz::course1`
- `jfz::lesson-a`
- `type::terminology`, `type::grammar`, or another genuinely useful type

Use three priority subdecks beneath one parent deck so new cards are introduced by priority without repeated repositioning:

- `JFZ Vocab::10 High`
- `JFZ Vocab::20 Medium`
- `JFZ Vocab::30 Low`

The user studies only the parent `JFZ Vocab` deck. Keep the `priority::*` tags as searchable metadata even though deck placement now controls new-card priority. The parent should contain no cards.

## File conventions

Save generated vocabulary TSVs in `vocabs/`. Use one file per lesson unless the user asks for a combined export.

Filename pattern:

`jfz<course-number>-lesson-<lesson-id>.tsv`

Example:

`vocabs/jfz1-lesson-a.tsv`

Use UTF-8 tab-separated text. Use the `JFZ Vocab` note type with fields `Front`, `Back`, `TTS`, and `Audio`, and export five TSV columns:

1. `Front` -> Anki `Front` (existing learner-facing Japanese with HTML ruby/furigana; preserve display behavior)
2. `Back` -> Anki `Back` (existing compact HTML answer)
3. `TTS` -> Anki `TTS` (plain Japanese for HyperTTS; not displayed to the learner)
4. `Tags` -> Anki tags
5. `Deck` -> the priority subdeck matching the note's `priority::*` tag

Recommended preamble:

```text
#separator:Tab
#html:true
#notetype:JFZ Vocab
#tags column:4
#deck column:5
#columns:Front	Back	TTS	Tags	Deck
```

Do not add a normal header row beneath this preamble; `#columns` provides column labels without creating a flashcard.

Keep the existing answer formatting as compact HTML. Preserve Reading, Meaning, Usage, Lesson, Priority, and any other existing metadata when applicable. Do not include `JFZ form`. Merge `Source` into `Lesson` as `<lesson code> <source>`, for example `JFZ1-13 New Words`, and do not display a separate `Source` label. If no source is recorded, retain the lesson code alone:

```html
<b>Reading:</b> ほん<br><b>Meaning:</b> book<br><b>Lesson:</b> JFZ1-A<br><b>Priority:</b> high
```

Example data row, with literal tab characters between the five columns:

```text
<ruby>本<rt>ほん</rt></ruby>	<b>Reading:</b> ほん<br><b>Meaning:</b> book<br><b>Lesson:</b> JFZ1-A<br><b>Priority:</b> high	本	jfz::course1 jfz::lesson-a priority::high	JFZ Vocab::10 High
```

Keep the first field stable across exports because Anki uses it to identify duplicates during updates. Do not casually change punctuation, spelling, or reading annotations in that field after import.

### TTS and Audio

Generate a nonempty `TTS` value for every card: the exact Japanese text to be sent to ElevenLabs through HyperTTS. Use plain Japanese only, with no HTML, ruby/rt tags, English, romaji, explanations, or metadata. Preserve natural Japanese punctuation for rhythm, pauses, and intonation.

Preserve normal Japanese orthography and kanji when they provide useful lexical/contextual information. Remove ruby markup and its reading annotations to recover the written text; do not mechanically substitute every kanji with its kana reading. If the intended pronunciation is genuinely ambiguous without sufficient context, replace only the ambiguous portion with kana, using the lesson's intended reading.

Examples (`Front` -> `TTS`):

- `<ruby>犬<rt>いぬ</rt></ruby>` -> `犬`
- `<ruby>分<rt>わ</rt></ruby>かりますか` -> `分かりますか`
- `もう<ruby>一度<rt>いちど</rt></ruby><ruby>言<rt>い</rt></ruby>ってください` -> `もう一度言ってください`
- `<ruby>何<rt>なに</rt></ruby>` -> `なに`
- `<ruby>何<rt>なん</rt></ruby>ですか` -> `何ですか`

For patterns, replace each placeholder `〜` or `～` with one full-width space (`　`, U+3000) in TTS to give the voice a pause. For example, `日本語で～です` -> `日本語で　です`. Keep the placeholder in Front/Back. For alternative forms, use the lesson's primary form for one utterance and preserve the alternatives in Front/Back. For alternative pronunciations explicitly given by the course, include all given pronunciations in TTS, separated by one full-width space (`　`, U+3000), for example `ひき　びき　ぴき`. Do not add pronunciations that the course does not give. Make ambiguous isolated particle/counter readings explicit (for example, topic `は` -> `わ`, counter `～人` -> `　じん`).

`Audio` is reserved exclusively for HyperTTS. Codex must not populate or modify it, generate audio filenames, `[sound:...]` tags, URLs, or audio data. Do not include Audio even as a blank TSV column; leave it unmapped during imports so future updates cannot overwrite generated audio.

Validate five columns on every data row, a nonempty plain-Japanese TTS value, unchanged Front/Back/tags/deck on format-only updates, and the existing ruby and priority-routing requirements. No Audio column is permitted.

## Six-deck add-on workflow

JFZ Study Companion is installed and active; see `anki-addon/README.md`. Learned status persists through Relearning. Kanji Words requires learned vocabulary AND all original constituent kanji; kana-only notes qualify for Vocab Reversed only. Matching animated kanji/kana cells belong only on non-reversed Kanji Words. Reverse fronts show English Meaning only. Preserve source data, IDs, scheduling, Audio and TSV mappings; leave add-on fields unmapped. Inherit source priorities; the user sets daily limits.

## Anki import procedure

The user prefers to handle Anki imports manually because automating the Anki UI has been tedious and unreliable. Completing a normal JFZ lesson process means delivering the validated TSV file, not opening or changing Anki. Use Computer Use with Anki only when the user explicitly requests that Codex perform the import or another Anki operation.

When existing kanji cards need moving after import, provide one pasteable Anki Browse query in a code block per destination deck, matching only the affected notes by their stable SVG filenames in `Front`. Name the destination deck for each query. The user can select the results and use **Cards → Change Deck** while preserving scheduling. See the [kanji import guide](kanji/README.md#import-into-anki) for the query format.

When handing off the first TSV after the user resumes this workflow, or whenever the user says they have forgotten the process, include a concise manual import reminder with the exact generated file path. After that, do not repeat the full instructions on every run unless requested.

The study target is the parent deck `JFZ Vocab`, with cards stored in its `10 High`, `20 Medium`, and `30 Low` priority subdecks.

Configure the parent deck with `New Card Gather Order: Deck`. Use `New Card Sort Order: Order gathered`; the tested `Card type, then order gathered` setting is equivalent within each logical deck, whose cards share one card type. Set the parent's `New cards/day` to the user's desired total daily allowance. Set each priority subdeck's own new-card allowance high enough not to constrain gathering. When studying the parent, Anki exhausts available High cards first, then fills the remaining daily allowance from Medium, then Low. Due reviews and learning cards remain scheduler-driven across all subdecks.

Current verified Anki state: the shared `Default` preset already uses `Deck` gathering, `Card type, then order gathered`, sequential insertion, and a 20-card daily new limit. This works for the present priority hierarchy. The preset is also used by the user's unrelated Italian deck, so do not modify this shared preset merely to rename the equivalent sort choice or change the JFZ daily limit. If JFZ later needs different settings, create/clone a dedicated JFZ preset and apply it deliberately to the parent and relevant subdecks.

The TSV preamble can cause Anki to create the deck automatically; creating it separately is usually unnecessary. In the tested macOS Anki version, use `File > Import...` because the bottom `Import File` and `Create Deck` controls can open dialogs that are poorly exposed to accessibility automation.

In the file picker, `Command+Shift+G` can navigate directly to the absolute TSV path.

Before importing, verify:

- Separator is `Tab`.
- `Allow HTML in fields` is enabled.
- Note type is `JFZ Vocab` with `Front`, `Back`, `TTS`, and `Audio` fields.
- Column 5 is recognized as the per-note deck destination, routing cards to the appropriate priority subdeck.
- `Front` maps to column 1 (`Front`).
- `Back` maps to column 2 (`Back`).
- `TTS` maps to column 3 (`TTS`).
- `Tags` maps to column 4 (`Tags`).
- `Audio` is unmapped (`Nothing`); do not map a blank column to it.
- Existing notes are set to `Update` when re-importing corrected material.

The `#columns` directive labels columns but did not automatically produce the correct Back/Tags mapping in the tested Anki version. Always inspect Front/Back/TTS/Tags/Deck mapping and confirm Audio is unmapped before pressing Import.

After import, verify the import summary and visually confirm the deck's new-card count. Do not sync Anki unless the user explicitly requests it, since syncing transmits changes to AnkiWeb.

### Efficient Anki UI playbook

Use this sequence for repeatable imports and updates:

1. If Anki's Browse window is open, close only that window to return to the main window. Do not edit notes individually when a TSV update can do the job.
2. Open Import with `Command+Shift+I`. This was more reliable than clicking the bottom `Import File` control.
3. In the macOS file chooser, press `Command+Shift+G` immediately. Set the path field to the absolute TSV path, such as `/Users/zekumoru/fromzero/vocabs/jfz1-lesson-a.tsv`, and press Return.
4. Returning from `Go to Folder` selects the file. Fetch fresh UI state, verify that the intended TSV row is selected and that the `Open` button is enabled, then click `Open`.
5. In Anki's import screen, scroll down to `Field mapping`. Verify `Front -> 1`, `Back -> 2`, `TTS -> 3`, `Tags -> 4`, `Deck -> 5`, and `Audio -> Nothing` every time; do not assume the previous mapping persisted.
6. Confirm `Existing notes: Update` before re-importing corrected material.
7. Import and inspect the results. The accessibility tree may expose only `18 notes found`; use a screenshot when the added/updated/skipped counts are visually present but absent from the tree.
8. Close the result window and verify that the deck did not unexpectedly gain cards after an update. Do not treat the deck list's `New` number as the total collection size: Anki caps that display at the deck's daily new-card limit (20 in the current setup). Use the import summary or Browse note count for total added cards.

Avoid these unreliable paths:

- Do not create the deck separately before importing. The TSV `#deck` directive creates it.
- Do not type a deck name after clicking `Create Deck` unless a visible, freshly inspected text field is present. In testing, text sent to an unexposed modal was interpreted as Anki shortcuts and opened the Add window.
- Do not rely on accessibility clicks against file-list rows when the macOS chooser has horizontally scrolled or stale indices. Prefer `Command+Shift+G` with the absolute file path.
- Do not send `Command+Shift+G` until the actual macOS file chooser is open; otherwise keystrokes and path characters can trigger unrelated Anki shortcuts.
- Do not reuse element indices after any click, scroll, menu opening, or window change. Fetch fresh application state first.
- In a mapping popover, the desired column can be visually or accessibly omitted below the focused column. Use `Down`, then `Return` as needed, and verify the selected column label instead of repeatedly reopening the menu; Tags is now `4: Tags`.
- The main-window `Browse` control can trigger a transient Computer Use `noWindowsAvailable` error during the secondary-window transition. Anki app targeting may also re-raise the main window even when Browse is foreground and the main window was manually minimized. This is a control/accessibility failure, not an Anki database error. Retry a fresh state once. If Browse still cannot remain exposed, do not send blind destructive keystrokes: ask the user to search the exact lesson tag, verify the result count, select all, and delete manually; then automate the replacement import through the reliable main-window flow.

Changing the first field in a TSV causes Anki to treat the row as a new note instead of an update. When retrofitting mandatory HTML ruby onto already imported fronts, do not simply re-import changed first fields because that creates duplicates. Use a deliberate migration: either edit the existing Anki notes while preserving their identities, or—after warning that scheduling history will be lost—delete and cleanly re-import the affected cards. Ask the user before any destructive delete/replace operation.

## JFZ website navigation playbook

Use the user's already-open, authenticated Safari session. Start with a fresh full accessibility state for Safari and confirm the current course/lesson URL before acting.

Observed URL structure:

- Lesson overview: `https://www.fromzero.com/courses/jfz1/A`
- Instructional section 1: `https://www.fromzero.com/courses/jfz1/A/1`
- Instructional section 2: `https://www.fromzero.com/courses/jfz1/A/2`
- Quiz section: `https://www.fromzero.com/courses/jfz1/A/3`

Generalize the course and lesson identifiers when moving to later material. Prefer visible overview buttons and previous/next lesson links. If direct navigation is necessary, use only a URL derived from the confirmed current JFZ structure; do not guess unrelated routes.

The lesson overview exposes numbered section buttons in the accessibility tree. For vocabulary extraction, expand `Hiragana` and `Katakana` and inspect their subsections for words, rather than skipping the whole group. Include vocabulary pages such as `Everyday Katakana`; skip character-only charts, writing drills, and `Lesson Quiz`. Inspect the other relevant instructional sections as usual. For grammar-only requests, follow the narrower Grammar/Q&A scope above. On an instructional page, a single full accessibility read may include headings, explanatory prose, example tables, Japanese text, translations, and bottom navigation even when not all content is visible onscreen. Extract from that tree before scrolling.

For long pages, Safari may report a partial accessibility range such as `showing 0-118 of 323 items`, and scrolling may change the scrollbar without changing the returned text range. When this occurs:

- Scroll Safari's outer page `scroll area`, not an embedded YouTube/video scroll area or the HTML-content node.
- Fetch fresh state after scrolling; never reuse old indices.
- Use `End` or a screenshot only to establish whether content remains below; do not repeatedly scroll when the tree is static.
- Follow the page's bottom navigation link to the next instructional section when it is exposed.
- Do not play embedded videos or audio merely to search for vocabulary; prefer the lesson's written examples and translations unless the user explicitly requests audiovisual extraction.

Do not change the JFZ Version Selector for extraction. The user's account may be displaying Progressive mode, but the exported cards must normalize mixed Progressive forms to complete kana and add furigana to kanji according to this file's reading-level rules.

When reading JFZ examples, keep the exact lesson form and translation in extraction notes. Standard kanji spellings may be added to cards only when unambiguous; otherwise retain full kana. Do not treat standalone sounds, pronunciation-table syllables, YouTube titles, company names, footer text, or navigation labels as vocabulary merely because they appear in the accessibility tree.

## Current test artifact and lessons learned

`vocabs/jfz1-lesson-a.tsv` is the first test export. It imported 18 notes into `Japanese From Zero` before the migration to `JFZ Vocab`.

The test demonstrated that the complete workflow is viable:

JFZ lesson inspection -> vocabulary selection -> priority/type tagging -> TSV generation -> Anki deck creation -> card import.

Known limitations of the vocabulary card format:

- Reading, meaning, lesson, and priority are stored together as HTML on the Back rather than as independently searchable fields.
- The learner already knows hiragana and katakana, so Progressive kana/romaji scaffolding is neither needed nor desired. Kanji must still include furigana.
- TSVs maintain source notes only. The add-on unlocks the agreed additional card types from these same notes; do not export duplicate notes for derived decks.
- TTS is plain Japanese in a separate hidden field; Audio remains unmapped and is populated exclusively by HyperTTS. Do not copy or download lesson audio unless the user requests it and usage is permitted.
- Separating the metadata into individual fields would require changing `JFZ Vocab` and migrating existing notes.

The first test mistakenly treated terminology as a replacement for priority. Correct this in future exports: every word receives high/medium/low, with terminology represented separately as a type tag. If revising the existing test file, use:

- `漢字`: high + `type::terminology`
- `ふりがな`: medium + `type::terminology`
- `ローマ字`: medium + `type::terminology`

## Reporting

After each run, tell the user:

- Which lesson and sections were inspected.
- How many vocabulary notes were selected.
- Which file was created or updated.
- That the TSV is ready for the user's import. If Anki work was explicitly requested, state whether Anki was changed and how many notes were added, updated, or skipped.
- On the first handoff after the workflow is resumed, or when requested, include the concise manual Anki import steps and the exact TSV path.
- Any questionable exclusions or priority judgments worth reviewing.
- Any limitation encountered, especially incomplete page access, hidden quiz content, ambiguous spellings, import mapping issues, or missing audio.
