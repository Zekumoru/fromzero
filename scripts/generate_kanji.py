#!/usr/bin/env python3
"""Generate Anki kanji notes and animated KanjiVG media from JFZ vocabulary."""

import argparse
import csv
from gzip import GzipFile
from html import escape, unescape
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
KANJIVG_REV = "610091ce618cf757ed1357a8954cd65283e015d6"
KANJIVG_URL = f"https://raw.githubusercontent.com/KanjiVG/kanjivg/{KANJIVG_REV}/kanji"
KANJIDIC_URL = "https://www.edrdg.org/pub/Nihongo/kanjidic2.xml.gz"
MEANING_OVERRIDES = {"屋": ("house", "building", "store")}
SVG_NS = "http://www.w3.org/2000/svg"
PRIORITIES = ("high", "medium", "low")
GRAMMAR_KANJI = frozenset(
    "何誰好嫌大欲良円万年月日曜願個本枚"
    "来帰走分語人時半午前後間左右上下隣横匹"
    "食飲買売"
    "臭透明赤青黒白茶色黄美味結構新古暑寒冷小"
    "話行泳高安面可愛怖哀想丈夫駄目忙残念"
    "書読頃"
    "父母兄姉"
    "広狭多少遠近甘苦酸優痛綺麗便利効"
    "洗拾死運嗅打殺消凄寝"
    "寂嬉楽難簡単見聞観聴"
    "故婚質問電宿題事勉強練習旅物野球"
    "眠遅早起坊"
)
COLUMNS = ("Front", "Back", "Tags", "Deck")


def is_kanji(char):
    return char == "〇" or unicodedata.name(char, "").startswith(
        ("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-")
    )


def lesson_order(path):
    course, lesson = re.fullmatch(r"jfz(\d+)-lesson-([a-z]+|\d+)", path.stem).groups()
    # Lettered introductory lessons precede numbered lessons in each course.
    return (int(course), 1, int(lesson)) if lesson.isdigit() else (int(course), 0, lesson)


def read_vocabulary(directory):
    cards = {}
    vocabulary = {}
    for path in sorted(directory.glob("jfz*-lesson-*.tsv"), key=lesson_order):
        with path.open(encoding="utf-8", newline="") as source:
            rows = csv.reader((line for line in source if not line.startswith("#")), delimiter="\t")
            for front, back, *_ in rows:
                # Find characters in the word itself, not in its reading or usage notes.
                word = unescape(re.sub(r"<rt>[^<]*</rt>|<[^>]+>", "", front))
                kanji = dict.fromkeys(char for char in word if is_kanji(char))
                if not kanji:
                    continue
                fields = dict(re.findall(r"<b>([^<]+):</b> (.*?)(?=<br>|$)", back))
                priority = PRIORITIES.index(fields["Priority"])
                key = word, fields["Reading"]
                if key in vocabulary:
                    raise ValueError(f"Ambiguous vocabulary entry: {key}")
                vocabulary[key] = front, fields["Meaning"]
                for char in kanji:
                    card = cards.setdefault(char, {
                        "file": path.name,
                        "lesson": fields["Lesson"].split()[0].rstrip(";"),
                        "priority": priority,
                        "examples": [],
                        "glosses": [],
                    })
                    card["priority"] = min(card["priority"], priority)
    load_contexts(ROOT / "kanji/context/meanings.tsv", cards, vocabulary)
    return cards


def dictionary_readings(entry, reading_type):
    readings = entry.findall(f"reading_meaning/rmgroup/reading[@r_type='{reading_type}']")
    # KANJIDIC2 puts okurigana after a dot and marks affix positions with hyphens.
    kana = (reading.text.partition(".")[0].strip("-") for reading in readings if reading.text)
    return ", ".join(dict.fromkeys(value for value in kana if value))


def load_kanji_dictionary(characters):
    characters = set(characters)
    if not characters:
        return {}

    with urlopen(KANJIDIC_URL, timeout=30) as response, GzipFile(fileobj=response) as source:
        dictionary = ET.parse(source)
    entries = {}
    for entry in dictionary.findall("character"):
        char = entry.findtext("literal")
        if char not in characters:
            continue
        glosses = [
            meaning.text for meaning in entry.findall("reading_meaning/rmgroup/meaning")
            if meaning.text and meaning.get("m_lang", "en") == "en"
        ]
        glosses = MEANING_OVERRIDES.get(char, glosses)
        if glosses:
            entries[char] = {
                "glosses": glosses,
                "kunyomi": dictionary_readings(entry, "ja_kun"),
                "onyomi": dictionary_readings(entry, "ja_on"),
            }

    missing = characters - entries.keys()
    if missing:
        raise ValueError(f"No English KANJIDIC2 meaning for {', '.join(sorted(missing))}")
    return entries


def load_contexts(path, cards, vocabulary):
    """Keep editorial choices stable while sourcing ruby and translations from vocabulary."""
    seen = set()
    with path.open(encoding="utf-8", newline="") as source:
        rows = csv.reader(source, delimiter="\t")
        if next(rows, []) != ["Kanji", "Word", "Reading", "Gloss", "Note"]:
            raise ValueError(f"Invalid context header in {path}")
        for line, (char, word, reading, gloss, note) in enumerate(rows, 2):
            key = word, reading
            if char not in cards or char not in word or key not in vocabulary:
                raise ValueError(f"{path}:{line}: unknown example for {char}: {key}")
            examples = cards[char]["examples"]
            if (char, key) in seen or len(examples) >= 5:
                raise ValueError(f"{path}:{line}: duplicate or excess example for {char}")
            if not gloss.strip() or note not in ("-", "lexicalized", "phonetic", "conventional spelling"):
                raise ValueError(f"{path}:{line}: invalid gloss or note for {char}")
            seen.add((char, key))
            front, translation = vocabulary[key]
            qualifier = "" if note == "-" else f" <i>({note})</i>"
            cards[char]["glosses"].extend(gloss.split(", "))
            label = gloss[0].upper() + gloss[1:]
            examples.append(f"{escape(label)} — {front} ({translation}){qualifier}")
    missing = "".join(char for char, card in cards.items() if not card["examples"])
    if missing:
        raise ValueError(f"Select contextual meanings in {path} for {missing}")


def animated_svg(char):
    codepoint = f"{ord(char):05x}"
    url = f"{KANJIVG_URL}/{codepoint}.svg"
    with urlopen(url, timeout=30) as response:
        original = ET.parse(response).getroot()

    paths = original.find(f"{{{SVG_NS}}}g[@id='kvg:StrokePaths_{codepoint}']")
    strokes = [] if paths is None else [p.attrib["d"] for p in paths.iter(f"{{{SVG_NS}}}path")]
    if not strokes:
        raise ValueError(f"No KanjiVG strokes found for {char} ({url})")

    svg = ET.Element("svg", xmlns=SVG_NS, viewBox=original.attrib["viewBox"])
    ET.SubElement(svg, "metadata").text = (
        f"Animated adaptation of KanjiVG ({url}), copyright Ulrich Apel, "
        "https://kanjivg.tagaini.net/. Licensed under CC BY-SA 3.0: "
        "https://creativecommons.org/licenses/by-sa/3.0/"
    )
    drawing = ET.SubElement(svg, "g", fill="none", attrib={
        "stroke-width": "3", "stroke-linecap": "round", "stroke-linejoin": "round",
    })
    guide = ET.SubElement(drawing, "g", stroke="#858585")
    # Animate the wider black outline with the light ink for contrast in both modes.
    outline = ET.SubElement(drawing, "g", stroke="#222", attrib={"stroke-width": "5"})
    ink = ET.SubElement(drawing, "g", stroke="#fff")
    for index, stroke in enumerate(strokes):
        ET.SubElement(guide, "path", d=stroke)
        begin = f"{180 + index * 320}ms"
        for layer in (outline, ink):
            # Normalize each path to length 1 so a full-length dash can reveal it.
            path = ET.SubElement(layer, "path", d=stroke, pathLength="1", visibility="hidden", attrib={
                "stroke-dasharray": "1 1", "stroke-dashoffset": "1",
            })
            ET.SubElement(path, "set", attributeName="visibility", to="visible", begin=begin)
            ET.SubElement(path, "animate", {
                "attributeName": "stroke-dashoffset", "from": "1", "to": "0",
                "begin": begin, "dur": "320ms", "fill": "freeze",
            })

    numbers = original.find(f"{{{SVG_NS}}}g[@id='kvg:StrokeNumbers_{codepoint}']")
    if numbers is not None:
        labels = ET.SubElement(svg, "g", id="stroke-numbers", attrib={
            "font-family": "sans-serif", "font-size": "8", "fill": "#555",
            "stroke": "#fff", "stroke-width": "1", "stroke-linejoin": "round",
            "paint-order": "stroke",
        })
        for number in numbers.findall(f"{{{SVG_NS}}}text"):
            ET.SubElement(labels, "text", transform=number.attrib["transform"]).text = number.text

    ET.indent(svg)
    return ET.tostring(svg, encoding="unicode") + "\n"


def write_cards(output, cards, assets, dictionary):
    media = output / "assets"
    media.mkdir(parents=True, exist_ok=True)
    lessons = {}
    for char, (filename, svg) in assets.items():
        (media / filename).write_text(svg, encoding="utf-8")
        if char not in cards:
            continue
        card = cards[char]
        lesson = card["lesson"]
        course, lesson_id = lesson.lower().split("-", 1)
        if char in GRAMMAR_KANJI:
            priority = "very high"
            subdeck = "05 Very High"
        else:
            priority = PRIORITIES[card["priority"]]
            subdeck = f"{(card['priority'] + 1) * 10} {priority.title()}"
        examples = "<br>".join(card["examples"])
        entry = dictionary[char]
        # Keep dictionary entries intact, including commas inside a definition.
        meanings = ", ".join(dict.fromkeys([*card["glosses"], *entry["glosses"]]))
        # A fresh URL restarts playback while the saved media reference stays stable.
        front = (
            f'<img src="{filename}" width="200" style="cursor: pointer" '
            """onclick="this.src = this.src.split('?')[0] + '?replay=' + Date.now()">"""
        )
        back = (
            f"<b>Meaning:</b><br>{examples}"
            f"<br><b>Dictionary:</b> {escape(meanings, quote=False)}"
            f"<br><b>Kun'yomi:</b> {escape(entry['kunyomi'] or '—', quote=False)}"
            f"<br><b>On'yomi:</b> {escape(entry['onyomi'] or '—', quote=False)}"
            f"<br><b>Lesson:</b> {lesson}<br><b>Priority:</b> {priority}"
        )
        priority_tag = priority.replace(" ", "-")
        tags = f"jfz::course{course[3:]} jfz::lesson-{lesson_id} priority::{priority_tag} type::kanji"
        deck = f"JFZ Kanji::{subdeck}"
        lessons.setdefault(card["file"], []).append((front, back, tags, deck))

    for filename, rows in lessons.items():
        with (output / filename).open("w", encoding="utf-8", newline="") as tsv:
            tsv.write("#separator:Tab\n#html:true\n#notetype:JFZ Kanji\n")
            tsv.write("#tags column:3\n#deck column:4\n")
            tsv.write("#columns:" + "\t".join(COLUMNS) + "\n")
            csv.writer(tsv, delimiter="\t", lineterminator="\n").writerows(rows)
    return len(lessons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--limit", type=int, help="generate the first N unique kanji")
    selection.add_argument("--kanji", help="generate only these characters, e.g. 日本語")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.kanji is not None:
        selected = list(dict.fromkeys("".join(args.kanji.split())))
        if not selected or any(not is_kanji(char) for char in selected):
            parser.error("--kanji requires one or more kanji characters")

    try:
        cards = read_vocabulary(ROOT / "vocabs")
        if not cards:
            raise ValueError("No JFZ kanji vocabulary found in vocabs/")
        if args.kanji is None:
            selected = list(cards)[:args.limit]
        dictionary = load_kanji_dictionary(char for char in selected if char in cards)
        assets = {
            char: (f"jfz-kanji-{ord(char):05x}.svg", animated_svg(char))
            for char in selected
        }
        lesson_count = write_cards(ROOT / "kanji", cards, assets, dictionary)
    except (OSError, ET.ParseError, ValueError, KeyError) as error:
        raise SystemExit(f"Kanji generation failed: {error}") from error

    no_examples = [char for char in selected if char not in cards]
    print(f"Generated {len(assets)} SVGs and {len(assets) - len(no_examples)} cards in {lesson_count} lesson TSVs.")
    if no_examples:
        print(f"SVG only (no vocabulary examples): {''.join(no_examples)}")


if __name__ == "__main__":
    main()
