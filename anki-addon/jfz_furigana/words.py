"""Read original HTML and compose equally sized character animations."""
import re
import unicodedata
from html import escape
from html.parser import HTMLParser

from .ruby import is_kanji


class WrittenText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.annotation = 0

    def handle_starttag(self, tag, attrs):
        if tag in {'rt', 'rp'}:
            self.annotation += 1

    def handle_endtag(self, tag):
        if tag in {'rt', 'rp'}:
            self.annotation = max(0, self.annotation - 1)

    def handle_data(self, data):
        if not self.annotation:
            self.parts.append(data)


def written_text(html):
    parser = WrittenText()
    parser.feed(html)
    return unicodedata.normalize('NFC', ''.join(parser.parts))


def meaning(back):
    match = re.search(r'<b>\s*Meaning:\s*</b>(.*?)(?=(?:<br\s*/?>\s*)?<b>[^<]+:</b>|$)', back, re.I | re.S)
    return match[1].strip().removesuffix('<br>') if match else ''


def constituents(text):
    # 々 repeats the preceding kanji, rather than representing another prerequisite.
    return {char for char in text if is_kanji(char) and char != '々'}


def animated_word(text, media_names):
    parts = []
    for char in text:
        prefix = 'kanji' if is_kanji(char) else 'kana'
        filename = f'jfz-{prefix}-{ord(char):05x}.svg'
        if filename in media_names:
            parts.append(f'<img class="jfz-character" src="{filename}" alt="{escape(char)}" '
                         'onclick="this.src=this.src.split(\'?\')[0]+\'?replay=\'+Date.now()">')
        else:
            parts.append(f'<span class="jfz-character jfz-text">{escape(char)}</span>')
    return '<span class="jfz-word">' + ''.join(parts) + '</span>'


WORD_CSS = '''
/* JFZ animated words: one equal-sized cell per character, wrapping on phones. */
.jfz-word { display: inline-flex; flex-wrap: wrap; justify-content: center; vertical-align: middle; font-size: clamp(80px, 26vw, 150px); }
.jfz-word .jfz-character { width: 1em; height: 1em; max-width: none; max-height: none; object-fit: contain; cursor: pointer; }
.jfz-word .jfz-text { display: inline-flex; align-items: center; justify-content: center; cursor: auto; }
'''
