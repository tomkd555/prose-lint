"""touten_text.py - touten.py's reading of running prose: its paragraphs, sentences and the marks it masks."""

from __future__ import annotations

import re

FENCE = re.compile(r"^\s*(```|~~~)")
SKIP_LINE = re.compile(
    r"^\s*(?:#{1,6}\s|>|\||<[!/a-zA-Z]|[-=*_]{3,}\s*$|\[[^\]]+\]:\s)"
)
LIST = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?")
FRONT = re.compile(r"\A﻿?---\r?\n.*?\n---\r?\n", re.DOTALL)
KANA = re.compile(r"[ぁ-ゖ]")
KANJI = re.compile(r"[一-鿿々〆]")
# What a mask hides: its 読点 are someone else's, or belong to a notation.
INLINE = re.compile(
    r"`[^`\n]*`"  # code
    r"|https?://[^\s）)」』>]+"  # a URL
    r"|「[^「」\n]*」|『[^『』\n]*』"  # a quotation or a title
    r"|（[^（）\n]*）|\([^()\n]*\)"  # a parenthesis
    r"|［[^［］\n]*］|【[^【】\n]*】"
)
MASK = "Ｘ"  # a full-width letter: sudachi reads a run of it as one noun
OPEN = "「『（(［【"
CLOSE = "）)」』】］"
END = "。！？!?"
COMMAS = "、，"


def paragraphs(text: str) -> list[tuple[str, list[int]]]:
    """Return the running prose as paragraphs: the masked string and, per character, its offset in `text`.

    Code, tables, headings, quotes and HTML stay out. A list item is a paragraph of its own. Inline code,
    URLs, quotations and parentheses are masked in place, so a 読点 inside one is never read or touched.
    """
    out: list[tuple[str, list[int]]] = []
    chars: list[str] = []
    offs: list[int] = []

    def mask(m: re.Match) -> str:
        s = m.group()
        return s[0] + MASK * (len(s) - 2) + s[-1] if s[0] in OPEN else MASK * len(s)

    def flush() -> None:
        if chars:
            out.append((INLINE.sub(mask, "".join(chars)), offs.copy()))
        chars.clear()
        offs.clear()

    front = FRONT.match(text)
    pos = front.end() if front else 0
    fence = False
    for line in text[pos:].splitlines(keepends=True):
        start, pos = pos, pos + len(line)
        body = line.rstrip("\r\n")
        if FENCE.match(body):
            fence = not fence
            flush()
            continue
        if fence or not body.strip() or SKIP_LINE.match(body):
            flush()
            continue
        item = LIST.match(body)
        if item:
            flush()
        lead = item.end() if item else len(body) - len(body.lstrip())
        for k in range(lead, len(body)):
            chars.append(body[k])
            offs.append(start + k)
    flush()
    return out


def sentences(par: str) -> list[tuple[int, int]]:
    """Return (start, end) of each sentence in a paragraph string, the closing mark inside."""
    spans, start = [], 0
    for i, ch in enumerate(par):
        if ch in END:
            spans.append((start, i + 1))
            start = i + 1
    if par[start:].strip():
        spans.append((start, len(par)))
    return [(a, b) for a, b in spans if KANA.search(par[a:b])]


def chars_of(sent: str) -> int:
    """Return the length of a sentence without spaces and 読点, so a deletion leaves it unchanged."""
    return len(re.sub(r"[\s、，]", "", sent))
