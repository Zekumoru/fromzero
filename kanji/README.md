# JFZ kanji cards

From the repository root, run one of these commands with Python 3.9 or later and internet access:

```sh
python3 scripts/generate_kanji.py --limit 5
python3 scripts/generate_kanji.py --kanji "日本語"
python3 scripts/generate_kanji.py
```

The generator reads `vocabs/` in course and lesson order (A–E before numbered lessons). A character belongs to the first lesson where it appears. Characters in `GRAMMAR_KANJI` get `very high` priority. The other characters take the highest priority among matching vocabulary notes. The back keeps the first example for each distinct reading shown for that character. If the character appears only with whole-word furigana, the back shows one compound example with its original reading and meaning.

Card backs show **Meaning**, **Kun'yomi**, **On'yomi**, **Readings**, **Lesson**, and **Priority** in that order. The English glosses and dictionary readings come from KANJIDIC2 by James William Breen and the Electronic Dictionary Research and Development Group. Kun'yomi and On'yomi show only the kana supplied by the kanji. For example, `た.べる` displays as `た`. A dash marks a reading type with no dictionary entry. The examples under **Readings** come from the JFZ vocabulary. [KANJIDIC2](https://www.edrdg.org/kanjidic/kanjd2index_legacy.html) · [CC BY-SA 4.0 license](https://www.edrdg.org/edrdg/licence.html)

Each run replaces the TSVs for lessons containing selected characters and regenerates their SVGs. A filtered run leaves other lesson files and media in place. Run without a filter to export all current cards. An explicitly requested character with no vocabulary examples gets an SVG only, if KanjiVG has a source for it.

## Import into Anki

1. As part of each full lesson handoff, Codex copies the lesson's new or updated SVG files from `kanji/assets/` directly into your Anki profile's `collection.media` folder. On macOS it is under `~/Library/Application Support/Anki2/<profile>/collection.media`.
2. In **File → Import**, select a lesson TSV from `kanji/` or a combined kanji TSV. Verify **JFZ Kanji**, **Allow HTML in fields**, and **Front → 1**, **Back → 2**, **Tags → 3**, **Deck → 4**. The Deck column routes new cards to **05 Very High**, **10 High**, **20 Medium**, or **30 Low** under **JFZ Kanji**. On re-import, set **Existing notes** to **Update** and **Match scope** to **Note type**.
3. Existing cards keep their current decks when updated by TSV. When a deck move is needed, provide one pasteable **Browse** query per destination deck, matching only the affected notes by their SVG filenames in `Front`. Select the matching cards and use **Cards → Change Deck** to move them to the stated destination. This preserves their review history and scheduling.

For example, to move 書・読 to **JFZ Kanji::05 Very High**, paste:

```text
note:"JFZ Kanji" (Front:*jfz-kanji-066f8.svg* OR Front:*jfz-kanji-08aad.svg*)
```

To move 場・所 to **JFZ Kanji::10 High**, paste:

```text
note:"JFZ Kanji" (Front:*jfz-kanji-05834.svg* OR Front:*jfz-kanji-06240.svg*)
```

The SVG background is transparent, and each stroke has a white center and black outline. The numbers use KanjiVG's original positions. Click the kanji image to replay its stroke animation.

The animated SVGs are adapted from [KanjiVG](https://kanjivg.tagaini.net/) by Ulrich Apel and licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
