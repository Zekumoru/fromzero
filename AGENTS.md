# Japanese From Zero Study Workflows

This workspace supports three tasks using the user's subscribed Japanese From Zero (JFZ) lessons: extracting vocabulary for Anki, generating kanji cards from that vocabulary, and creating concise per-lesson grammar references.

## Required skill routing

Repository skills live in `.agents/skills/<name>/SKILL.md`. Invoke the applicable skills and read their complete instructions before doing the relevant work. If skill discovery is unavailable, read those exact files directly. Load multiple relevant skills together; they are instructions, not mutually exclusive execution stages.

- `Process start` or `start process` as a standalone, case-insensitive operative command: invoke `jfz-process`, `jfz-vocabulary`, `jfz-kanji` and `jfz-grammar` for the lesson currently open in Safari.
- Direct vocabulary extraction, vocabulary TSV edits or compound-deconstruction backfills: invoke `jfz-vocabulary`; use `jfz-process` for website navigation if lesson access is needed.
- Direct kanji work (readings, priorities, TSVs, SVGs): invoke `jfz-kanji`; also use `jfz-vocabulary` or `jfz-grammar` when their data or rules are needed.
- Grammar-only requests: invoke `jfz-grammar` and use the website navigation guidance in `jfz-process` as needed, without starting vocabulary or kanji extraction.
- Anki imports, note/card migration, add-on maintenance, display behavior or sync: invoke `jfz-anki` together with any relevant data-producing skills.
- Do not trigger a workflow merely because a command is quoted, discussed, documented or used as an example. For a full lesson, confirm the visible course and lesson identity rather than guessing.

## Global constraints

- Work only through the user's existing authenticated Safari session when accessing subscribed JFZ lessons. Never attempt to bypass the subscription, authentication, access controls, or other website restrictions. Work only through the access already available in the user's open browser session. Never answer or submit lesson exercises or change lesson progress.
- Preserve existing source data, stable Front identifiers, SVG filenames, note/card IDs, review history, scheduling and audio. Source TSVs hold only original notes; the Study Companion derives additional card types from those same notes.
- Use complete kana instead of Progressive mixed kana/romaji. The user already reads hiragana and katakana. All study-facing kanji in exported source HTML must have correct HTML ruby furigana; never use bare kanji or parenthetical readings as a substitute in source cards, including their examples and deconstructions. The add-on may hide readings dynamically in derived displays according to the established learned-kanji rules. Keep the annotated source intact. See `jfz-vocabulary` for the complete spelling and annotation rules.
- Codex prepares repository exports, tests changes and builds the add-on; the user installs updates, runs Setup, imports TSVs, moves cards and syncs. Updating cards or the add-on does not authorize live Anki operations; perform those only when explicitly requested. Do not change unrelated decks, presets or daily limits. Keep Audio exclusively for HyperTTS and add-on-managed fields out of TSV mappings.
- Keep task-specific rules in their owning skills rather than duplicating them here. Follow the actual data dependencies, preserve established preferences and report missing or uncertain material rather than guessing.
