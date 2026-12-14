"""Hide ruby annotations while preserving the original HTML around them."""

import re
import unicodedata
from html.parser import HTMLParser


def is_kanji(char):
    return char in "〇々" or unicodedata.name(char, "").startswith(
        ("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-")
    )


class RubyParser(HTMLParser):
    def __init__(self, source, learned):
        super().__init__()
        self.source = source
        self.learned = learned
        self.line_offsets = [0, *(match.end() for match in re.finditer("\n", source))]
        self.removals = []
        self.depth = 0
        self.annotation = None

    def source_offset(self):
        line, column = self.getpos()
        return self.line_offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag == "ruby":
            if self.depth == 0:
                start = self.source_offset()
                self.candidate = [(start, start + len(self.get_starttag_text()))]
                self.base_text = []
                self.annotation = None
                self.has_reading = False
                self.valid = True
            else:
                self.valid = False
            self.depth += 1
        elif self.depth == 1:
            if tag in {"rt", "rp"}:
                if self.annotation is not None:
                    self.valid = False
                else:
                    self.annotation = tag, self.source_offset()
                    self.has_reading |= tag == "rt"
            elif tag == "rb" and self.annotation is None:
                start = self.source_offset()
                self.candidate.append((start, start + len(self.get_starttag_text())))
            elif tag == "rtc":
                self.valid = False

    def handle_startendtag(self, tag, attrs):
        # A self-closing ruby or annotation is not a complete reading.
        if self.depth and tag in {"ruby", "rt", "rp", "rb", "rtc"}:
            self.valid = False

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag == "ruby":
            self.depth -= 1
            if self.depth == 0 and self.valid and self.has_reading and self.annotation is None:
                characters = {char for text in self.base_text for char in text if is_kanji(char)}
                # An iteration mark repeats a preceding character. Keep the annotation
                # if that character is outside this ruby and cannot be identified here.
                base = "".join(self.base_text)
                if any(char == "々" and (index == 0 or not is_kanji(base[index - 1]))
                       for index, char in enumerate(base)):
                    return
                characters.discard("々")
                if characters and characters <= self.learned:
                    self.remove_closing_tag()
                    self.removals.extend(self.candidate)
        elif self.depth == 1 and tag in {"rt", "rp"}:
            if self.annotation is not None and self.annotation[0] == tag:
                self.remove_closing_tag(self.annotation[1])
                self.annotation = None
            else:
                self.valid = False
        elif self.depth == 1 and tag == "rb" and self.annotation is None:
            self.remove_closing_tag()

    def remove_closing_tag(self, start=None):
        offset = self.source_offset()
        end = self.source.index(">", offset) + 1
        self.candidate.append((offset if start is None else start, end))

    def handle_data(self, data):
        if self.depth == 1 and self.annotation is None:
            self.base_text.append(data)


def hide_furigana(source, learned):
    if not learned or "<ruby" not in source.lower():
        return source
    parser = RubyParser(source, learned)
    parser.feed(source)
    parser.close()
    parts = []
    start = 0
    for left, right in parser.removals:
        parts.append(source[start:left])
        start = right
    parts.append(source[start:])
    return "".join(parts)


KANJI_CSS = """
/* JFZ contextual meanings */
details.jfz-context > summary {
    display: block;
    list-style: none;
    cursor: pointer;
    padding: .12em 0;
}
details.jfz-context > summary::-webkit-details-marker { display: none; }
details.jfz-context:not([open]) .jfz-full,
details.jfz-context[open] .jfz-progressive { display: none; }
"""


def context_line(original, learned):
    display = hide_furigana(original, learned)
    if display == original:
        return f'<div class="jfz-context">{original}</div>'
    # Both variants live in the tappable summary. Opening one row swaps its
    # text in place without expanding a second copy beneath it.
    return (
        '<details class="jfz-context"><summary>'
        f'<span class="jfz-progressive">{display}</span>'
        f'<span class="jfz-full">{original}</span>'
        '</summary></details>'
    )


READINGS_LABEL = re.compile(r"<b>\s*Readings:\s*</b>", re.IGNORECASE)
NEXT_LABEL = re.compile(
    r"(?:\s*<br\s*/?>)*\s*<b>\s*(?:Lesson|Priority|Meaning|Kun'yomi|On'yomi):\s*</b>",
    re.IGNORECASE,
)


def study_back(source, learned):
    label = READINGS_LABEL.search(source)
    if not label:
        return source
    start = label.end()
    next_label = NEXT_LABEL.search(source, start)
    end = next_label.start() if next_label else len(source)
    original = source[start:end]
    display = hide_furigana(original, learned)
    if display == original:
        return source
    disclosure = f"<details><summary>Original readings</summary>{original}</details>"
    return source[:start] + display + disclosure + source[end:]


DECONSTRUCTION_LABEL = re.compile(r"<b>\s*Deconstruction:\s*</b>", re.IGNORECASE)
SECTION_LABEL = re.compile(r"(?:\s*<br\s*/?>)*\s*<b>[^<>]+:\s*</b>", re.IGNORECASE)


def vocabulary_back(source, learned, outside_learned=None):
    """Change only Deconstruction ruby; optionally keep Words' other ruby hidden."""
    label = DECONSTRUCTION_LABEL.search(source)
    if not label:
        return source if outside_learned is None else hide_furigana(source, outside_learned)
    start = label.end()
    following = SECTION_LABEL.search(source, start)
    end = following.start() if following else len(source)
    prefix, section, suffix = source[:start], source[start:end], source[end:]
    if outside_learned is not None:
        prefix = hide_furigana(prefix, outside_learned)
        suffix = hide_furigana(suffix, outside_learned)
    return prefix + hide_furigana(section, learned) + suffix


REVERSE_OMISSIONS = re.compile(
    r"(?:<br\s*/?>\s*)?<b>\s*(?:Reading|Meaning):\s*</b>.*?"
    r"(?=(?:<br\s*/?>\s*)?<b>[^<]+:</b>|$)", re.IGNORECASE | re.DOTALL,
)


def reversed_back(display):
    """Omit duplicate Meaning and singular Reading rows; retain kanji Readings."""
    details = REVERSE_OMISSIONS.sub("", display)
    return re.sub(r"^(?:\s*<br\s*/?>)+", "", details, flags=re.IGNORECASE)
