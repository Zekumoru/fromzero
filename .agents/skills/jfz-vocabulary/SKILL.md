---
name: jfz-vocabulary
description: >-
  Extract, select, prioritize and annotate Japanese From Zero vocabulary; author or update vocabs TSVs, including compound deconstruction backfills, contextual meanings, furigana, TTS, duplicate checks and export validation. Use for full lessons and direct vocabulary maintenance.
---

# Vocabulary extraction and TSV authoring

When extracting a lesson, use the signed-in Safari navigation playbook in `jfz-process`. Read every relevant instructional section: expand Hiragana and Katakana and check their subsections for actual vocabulary tables, including `Everyday Katakana`. Apply selection rules to these words even under kana headings; skip character-only charts, writing drills and Quiz sections unless explicitly requested. Extract vocabulary actually present, distinguishing ordinary words, grammar/function words, terminology and proper names. Include useful words explicitly taught in eligible tables and examples and assign priority based on study value. Prepare and validate the UTF-8 Anki-compatible TSV. Do not run unrelated workflows for a vocabulary-only request.

## Vocabulary selection

Include words that are useful for understanding or producing beginner Japanese. A word may still be included when it is less common if the lesson explicitly teaches it, but assign an appropriate lower priority.

Use the dictionary form for standalone verb and adjective cards. For verbs and い-adjectives, use the plain affirmative non-past form (`かく`, `あたらしい`). For な-adjectives, use the bare form (`べんり`). Keep other conjugations in grammar notes or card examples. Preserve the form of explicitly taught phrases and grammar patterns.

Consider useful vocabulary written in hiragana or katakana, including familiar loanwords taught as vocabulary and words found in subsections under Hiragana or Katakana. Knowing the scripts or recognizing an English loanword does not establish knowledge of the Japanese vocabulary. A kana parent heading or a practice-page title is not grounds to exclude actual vocabulary; distinguish words from isolated character drills.

When JFZ supplies an English translation for a word, phrase, or example, preserve that wording in the exported Meaning and corresponding kanji vocabulary examples. Do not replace, paraphrase, or expand it with your own translation or additional senses. If no translation is supplied, identify that gap before supplying your own meaning. On individual kanji cards, this translation accompanies the Japanese example. Follow `jfz-kanji` for contextual glosses and Dictionary ordering.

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

Follow the global complete-kana rule in `AGENTS.md`; do not add romaji as reading support.

The user prefers the standard kanji spelling on the front of vocabulary cards, even when JFZ displays the word only in kana. When the kanji spelling is unambiguous and normally used, convert the lesson's kana form to that kanji spelling on the Front. Apply the mandatory source-furigana rule in `AGENTS.md` using HTML ruby, for example `<ruby>本<rt>ほん</rt></ruby>`. Do not use parenthetical fallbacks such as `本（ほん）`. Audit every kanji-bearing Front and Back (including examples and compound deconstructions) before import to ensure all study-facing kanji have `<ruby>...</ruby>` with a corresponding `<rt>` reading. Preserve annotated source HTML even after the add-on hides learned readings. Use a kana-only front when the word is normally written in kana, has no standard kanji form, or the intended kanji is uncertain. Kana-only words need no duplicate reading annotation.

When adding kanji that the current JFZ display shows only in kana, preserve the lesson/source metadata so the card does not imply that JFZ explicitly taught that kanji. If the standard spelling is ambiguous, keep the exact full-kana lesson form rather than guessing a kanji spelling.

## Priority system

Include all entries taught in `New Words` and `Vocabulary Groups` and assign them `high` priority, including familiar loanwords. If a note with the same word and meaning already exists, keep its Front and raise its priority to `high` if needed.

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

For original vocabulary study, the user studies the parent `JFZ Vocab` deck, not individual priority subdecks. Keep the `priority::*` tags as searchable metadata even though deck placement now controls new-card priority. The parent should contain no cards.

## File conventions

Save generated vocabulary TSVs in `vocabs/`, one per lesson. For every full lesson run and when requested for scoped work, prepare one temporary combined vocabulary TSV in the repository root with new notes and any earlier-card updates. Keep individual lesson files; delete temporary exports, commit and push only when asked.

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

Keep the existing answer formatting as compact HTML. Preserve Reading, Meaning, optional Deconstruction (see below), Usage, Lesson, Priority, and any other existing metadata when applicable. Do not include `JFZ form`. Merge `Source` into `Lesson` as `<lesson code> <source>`, for example `JFZ1-13 New Words`, and do not display a separate `Source` label. If no source is recorded, retain the lesson code alone:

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

For patterns, replace each placeholder `〜` or `～` with one full-width space (`　`, U+3000) in TTS to give the voice a pause. For example, `日本語で～です` -> `日本語で　です`. Keep the placeholder in Front/Back.

When the Front lists alternative forms or readings separated by `／`, or the course explicitly gives multiple pronunciations, include every distinct pronunciation once in TTS, in source order. Separate them with one full-width space (`　`, U+3000). Preserve the alternatives in Front/Back. Do not add pronunciations the course does not give.

- `酒／お酒` -> `さけ　おさけ`
- `伯父さん／叔父さん` -> `おじさん` (both spellings sound the same)
- `～匹` -> `ひき　びき　ぴき`

Make ambiguous isolated particle/counter readings explicit (for example, topic `は` -> `わ`, counter `～人` -> `　じん`).

`Audio` is reserved exclusively for HyperTTS. Codex must not populate or modify it, generate audio filenames, `[sound:...]` tags, URLs, or audio data. Do not include Audio even as a blank TSV column; leave it unmapped during imports so future updates cannot overwrite generated audio.

Validate five columns on every data row, a nonempty plain-Japanese TTS value, unchanged Front/Back/tags/deck on format-only updates, and the existing ruby, deconstruction eligibility and priority-routing requirements. No Audio column is permitted. For deconstruction-only edits, apply the changes-only rules below.

## Compound kanji deconstruction

Generate a compact deconstruction as part of vocabulary processing for new entries and explicitly requested revisions of existing entries. It belongs to the source data, not a separately generated explanation in the add-on.

### Eligibility

- Include standalone lexical words with two or more constituent kanji, whether adjacent (喫煙, 搭乗券) or interspersed with kana/okurigana (乗り換え, compound verbs and similar inflected lexical words). Count kanji from the original Front's written text, excluding ruby readings and markup. Treat the iteration mark 々 according to the actual repeated character; do not treat it as an independent kanji or invent a second semantic component for simple repetition.
- Exclude kana-only words, single-kanji words with or without okurigana (e.g. 多い, 食べる), sentences, conversational phrases, grammar patterns and other multiword syntactic expressions. A lexicalized compound is eligible even when long or written with kana; eligibility depends on the lexical unit, not just character count, whitespace or `type::*` tags. Inspect ambiguous entries individually.
- Do not split off embedded compounds from sentence/phrase cards just to add this section, and do not create new vocabulary notes as part of deconstruction backfills. Leave ineligible Back HTML unchanged, with no empty heading or placeholder.

### Content and rendering contract

- Preserve the exact existing JFZ Meaning. Start with a kanji-by-kanji meaning breakdown, using short contextual English glosses separated by ` + `. Explain each constituent kanji even when several characters share a pronunciation; do not replace their individual meanings with a combined word gloss. For mixed forms, include the constituent's kana when that makes the construction clearer (e.g. 乗り + 換え). For phonetic spellings or lexicalized words, distinguish the characters' meanings from the word's meaning rather than inventing a literal derivation. Do not imply that a mnemonic is historical etymology.
- Add a line beneath the individual-kanji breakdown when a genuine smaller compound or word within the larger word adds useful meaning. Show those meaningful units with their contextual glosses, for example the electronic unit plus oven in 電子レンジ, or guidance plus place in 案内所. Verify the readings and contextual meanings of both levels. The extra line supplements rather than replaces the first; do not mechanically group every adjacent pair or add a redundant word-level line when it does not help.
- Follow with `→ ` and a brief literal or compositional interpretation where faithful and useful. Omit that line when it would invent a literal explanation. Keep the individual meanings, optional word-level grouping and interpretation compact, with no long prose, unrelated examples, romaji or repeated dictionary senses.
- Insert one labeled logical section immediately after the existing Meaning and before any following Usage/Lesson/Priority/other sections. Store it inside the existing `Back` HTML (not a separate TSV column or source Anki field). The exact bold `Deconstruction:` label provides a stable boundary for the existing Meaning parser. Use `<br>` for line breaks, with the arrow on its own line; preserve the current compact HTML format. The label is not part of Meaning and must never leak to a reverse question. Do not embed extra tabs or physical line breaks in a TSV data row.
- Decide meaning segmentation separately from pronunciation segmentation. All Japanese kanji in this section must have accurate HTML ruby furigana in the stored source. Where the source word's readings can be divided accurately, annotate individual constituents on both breakdown lines so learned readings can disappear independently. When a pronunciation cannot safely be split, keep one shared ruby annotation while still displaying each character's meaning inside that annotated group. For example, `<ruby style="ruby-align: center">今 (present) + 日 (day)<rt>きょう</rt></ruby>` explains both characters without claiming a separate pronunciation for either. Center the shared reading so its kana stay together rather than spreading over the English glosses. The shared reading stays until all kanji in that ruby are learned. Never invent individual readings to satisfy the meaning breakdown. For a regularly divided word such as 喫煙, the section remains:

```html
<b>Deconstruction:</b> <ruby>喫<rt>きつ</rt></ruby> (consume) + <ruby>煙<rt>えん</rt></ruby> (smoke)<br>→ Inhaling smoke
```

  In the full Back, prepend the existing `<br>` separator and preserve every other section. This is supplementary explanation, not a replacement translation. It must appear only on answers of all four vocabulary-derived card types, with furigana progressively hidden using learned constituent kanji. The source remains fully annotated; see `jfz-anki` for the display contract and maintenance requirements. During lesson processing, use these contextual character glosses to inform the individual kanji Meaning entries under `jfz-kanji`. For words without Deconstruction, use the standalone sense or the character’s role in the word. Keep the complete Deconstruction on vocabulary-derived answers only.

### Deconstruction maintenance

For explicitly requested deconstruction-only revisions, inspect the requested scope (all vocabulary TSVs when a corpus-wide review is requested). Review candidates individually and reconcile them as eligible, ineligible or requiring linguistic clarification; do not silently skip in-scope files or manufacture readings. Maintain exactly one Deconstruction section per eligible row and none for ineligible rows. Repeated revisions must be idempotent. Preserve row order, headers, Front, TTS, Tags, Deck, exact Meaning and all unrelated Back HTML; do not regenerate individual-kanji TSVs/SVGs solely for deconstruction changes. Validate the affected data, review the diff and report updated entries, exclusions/uncertainties and affected files. Use `jfz-anki` for separately requested live updates and add-on maintenance. Normal lesson processing follows the same content and eligibility rules for its new or updated entries.

## Prior terminology correction

The first test mistakenly treated terminology as a replacement for priority. Correct this in future exports: every word receives high/medium/low, with terminology represented separately as a type tag. If revising the existing test file, use:

- `漢字`: high + `type::terminology`
- `ふりがな`: medium + `type::terminology`
- `ローマ字`: medium + `type::terminology`
