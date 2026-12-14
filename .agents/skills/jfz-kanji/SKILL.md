---
name: jfz-kanji
description: >-
  Generate or update JFZ individual-kanji cards, examples, readings, priorities, KanjiVG SVGs and kanji TSVs from vocabulary and grammar data. Use for lesson runs and targeted kanji maintenance.
---

## Progressive contextual meanings

During each lesson, review every kanji in every selected vocabulary Front, including earlier notes reused or updated. Check the actual word, reading, English Meaning and any Deconstruction against the current selections in `kanji/context/meanings.tsv`. This is a lesson-based editorial decision made during processing, independent of Anki progress. The generator validates and renders the selections. The add-on only controls how they appear.

- Keep **one to five** entries per character, in display order. Start with the introducing word when useful. Add examples that teach a distinct contextual sense, pronunciation or useful application. Avoid near-duplicates and filler. At five, replace the least informative entry only if a candidate offers substantially more learning value. Keep the existing selection on a close call. Never exceed five for reading coverage. Other words remain available through Kanji Words.
- Each row is `Kanji`, `Word` (written Front without markup or ruby readings), `Reading` (exact vocabulary Reading), `Gloss` (short English meaning of this character here, in dictionary case, retaining capitals for proper nouns and I), and `Note` (`-`, `lexicalized`, `phonetic` or `conventional spelling`). Use the spelling and reading together to distinguish words like 何人. Keep entries for a character together. This file is editorial data, never an Anki import.
- Use the relevant character gloss in the vocabulary Deconstruction. Where absent, use the standalone sense or identify the character's role in context. Review each choice. Never assign the whole expression's meaning to an unrelated component. Mark opaque expressions `lexicalized`, e.g. 夫 in 大丈夫 gets “Man” alongside the word translation “okay”. Flag phonetic or conventional spellings where needed. Report uncertainties instead of inventing explanations.
- Use one logical line per example, plain, unbolded character gloss with an initial capital — fully annotated vocabulary Front (exact English Meaning), followed by an italic parenthesized note when applicable. Retain all original ruby and alternate readings. Never infer separate readings from a shared ruby annotation.
- Save vocabulary and selections before running `scripts/generate_kanji.py`. Keep each character in its first recorded lesson with its original Front and SVG filename. Reconcile all affected cards, including earlier lessons, against the saved choices. Verify the one-to-five limit, complete ruby, dictionary information, priority and stable identifiers. Include all changed earlier cards in the combined kanji import.

When using `--kanji`, include the existing cards from every lesson TSV the run will rewrite, alongside the kanji being created or updated. The generator replaces affected lesson TSVs.

Show KanjiVG's stroke numbers near the start of each stroke, using the original label positions. Keep the numbers visible throughout the animation, including during click-to-replay.

Use transparent SVG backgrounds. Animate each stroke's white center and black outline together so it remains readable in Anki's light and dark modes. When refreshing installed SVGs, replace them under their existing filenames so the cards continue to reference them.

Use the `JFZ Kanji` note type with `Front` and `Back` fields. The kanji TSV uses `#notetype:JFZ Kanji` and four columns in order: `Front`, `Back`, `Tags`, `Deck`.

Order the kanji Back sections as Meaning, Dictionary, Kun'yomi, On'yomi, Lesson and Priority. Start Dictionary with the contextual glosses in Meaning order, counting comma-separated senses separately. Keep each sense once, then append all remaining KANJIDIC2 senses in their original order, honoring generator overrides. For 構 this gives `structure, posture, stance, appearance, build, set up`. Keep both the example glosses and Dictionary contents unbolded. Only section headings use bold. Verify the complete reordered Dictionary alone supplies the reverse prompt. Never add a separate Readings list. See `jfz-anki` for answer layout and per-line furigana.

Use KANJIDIC2 for Kun'yomi and On'yomi. Show only the kana supplied by the single kanji. Remove the dictionary dot and any okurigana after it, strip prefix and suffix hyphens, and deduplicate the resulting kana. For 一, display `ひと-, ひと.つ` once as `ひと`.

### Grammar kanji priority

During a full lesson run, assign Very High priority to kanji in verbs and adjectives explicitly taught by the lesson, including entries under New Verbs and New Adjectives, and to kanji in forms explicitly taught as grammar. Verbs and adjectives qualify even when they are not targets of a separate grammar unit. Use the lesson's `grammars/` summary to identify grammar forms, such as the counter `～こ` (個) or the time suffix `はん` (半). Match each taught kana form to its spelling in the vocabulary TSV. Skip characters that only appear in interchangeable examples, not the verbs, adjectives, or grammar forms explicitly taught. Add qualifying characters to `GRAMMAR_KANJI` in `scripts/generate_kanji.py` and export them in their original lesson TSVs with stable Fronts.

These kanji cards use `Priority: very high`, `priority::very-high`, and `JFZ Kanji::05 Very High`. The leading zero sorts this subdeck first with Anki's `Deck` gather order. This priority applies only to `JFZ Kanji`. Other kanji take their highest vocabulary priority. See the [kanji import guide](../../../kanji/README.md#import-into-anki) and `jfz-anki` for moving already imported cards in place.
