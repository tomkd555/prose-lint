"""register_markup.py - register.py's removal of HTML and Markdown marks from a line, and the width of its letters."""

from __future__ import annotations

import html

import regex


def ascii_width(text: str) -> str:
    """Turn full-width Latin letters, digits and symbols into ASCII, one character for one."""
    return regex.sub(r"[！-～]", lambda m: chr(ord(m.group()) - 0xFEE0), text)


BLOCK_TAGS = (
    "p|div|li|td|th|tr|h[1-6]|hr|section|article|header|footer|nav|aside|table|thead|tbody|tfoot|"
    "ul|ol|dl|dt|dd|blockquote|figure|figcaption|caption|title|main|details|summary"
)
SKIP_TAGS = "script|style|pre"
# Inline elements a Markdown file may carry; a < before any other word is text, as in a<b.
INLINE_TAGS = (
    "a|abbr|b|br|cite|code|del|em|i|img|ins|kbd|mark|q|rp|rt|ruby|s|small|span|strong|sub|sup|u|wbr|"
    + BLOCK_TAGS
)
BREAK = "\x1e"  # marks the end of a unit inside one line
QUOTE = regex.compile('「[^」\n]*」|“[^”\n]*”|"[^"\n]*"')


def clean(line: str, normalize: bool, fmt: str = "md") -> str:
    """Remove tags from a line and turn block tags into unit breaks.

    With normalize, also remove Markdown emphasis and links, and apply ascii_width.
    """
    if "<" in line:
        line = regex.sub(r"(?is)<(rt|rp)\b[^>]*>.*?</\1\s*>", "", line)
        line = regex.sub(rf"(?i)</?(?:{BLOCK_TAGS})\b[^>]*>", BREAK, line)
        tag = (
            r"</?[A-Za-z][^<>]*>"
            if fmt == "html"
            else rf"(?i)</?(?:{INLINE_TAGS})\b[^<>]*>"
        )
        line = regex.sub(tag, "", line)
    if normalize:
        line = regex.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line)
        line = regex.sub(r"\*\*|__|~~|`", "", line)
    if "&" in line:
        line = html.unescape(line)
    return ascii_width(line) if normalize else line
