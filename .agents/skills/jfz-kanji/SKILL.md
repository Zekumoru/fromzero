---
name: jfz-kanji
description: >-
  Generate or update JFZ individual-kanji cards, examples, readings, priorities, KanjiVG SVGs and kanji TSVs from vocabulary and grammar data. Use for lesson runs and targeted kanji maintenance.
---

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

These kanji cards use `Priority: very high`, `priority::very-high`, and `JFZ Kanji::05 Very High`. The leading zero sorts this subdeck first with Anki's `Deck` gather order. This priority applies only to `JFZ Kanji`. Other kanji take their highest vocabulary priority. See the [kanji import guide](../../../kanji/README.md#import-into-anki) and `jfz-anki` for moving already imported cards in place.
