"""koyobun_structure.py - koyobun.py's checks on table headers and slide titles, the parts its sentence checks mask."""

from __future__ import annotations

import re

from koyobun_words import REFERRING, ROLE_WORDS, finding

# koyobun.py puts the folder of natural-japanese's textcore.py on sys.path before it imports this module.
from textcore import strip_trailing_symbols

TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
JAPANESE_RE = re.compile(r"[ぁ-ゟ゠-ヿ一-鿿々]")
SLIDE_RE = re.compile(r"^## Slide \d+$")


def _pos(m) -> tuple:
    return m.part_of_speech()


def _cells(row: str) -> list[str]:
    """Split a Markdown table row into its cells, without <br>, emphasis or code marks."""
    row = row.strip().removeprefix("|")
    row = row[:-1] if row.endswith("|") and not row.endswith("\\|") else row
    return [
        re.sub(r"<br\s*/?>", " ", c).replace("\\|", "|").strip().strip("*_`").strip()
        for c in re.split(r"(?<!\\)\|", row)
    ]


def _header_findings(line: int, cell: str, tok, mode) -> list[dict]:
    """Check one column header for a referring opening and a particle ending."""
    ms = list(tok.tokenize(cell, mode)) if cell else []
    if not ms:
        return []
    out = []
    first = ms[0].surface()
    ditto = first == "同" and (len(ms) == 1 or _pos(ms[1])[0] in {"空白", "補助記号"})
    # その他 names a category, and これまで and これから a time.
    named = len(ms) > 1 and (first, ms[1].surface()) in {
        ("その", "他"),
        ("その", "ほか"),
        ("これ", "まで"),
        ("これ", "から"),
    }
    if (first in REFERRING or ditto) and not named:
        out.append(finding(line, "table_deixis", cell, word=first))
    # Punctuation after the particle is dropped; a closing bracket stays, so the
    # が of 「h2（が）」 reads as a quoted token.
    while len(ms) > 1 and _pos(ms[-1])[0] == "補助記号" and _pos(ms[-1])[1] != "括弧閉":
        ms.pop()
    if _pos(ms[-1])[:2] == ("助詞", "格助詞") and ms[-1].surface() in {
        "が",
        "を",
        "に",
        "の",
    }:
        out.append(finding(line, "table_particle", cell, word=ms[-1].surface()))
    return out


def structure_findings(text: str, tok) -> list[dict]:
    """Check the column headers of each table and, in a pptx_text.py extract, the slide titles."""
    from sudachipy import SplitMode

    lines = text.split("\n")
    deck = any(SLIDE_RE.match(x) for x in lines)
    out: list[dict] = []
    slides: list[dict] = []
    fence: tuple[str, int] | None = (
        None  # the open fence's character and length, as textcore tracks it
    )
    for i, line in enumerate(lines):
        if m := FENCE_RE.match(line):
            run = m.group(1)
            if fence is None:
                fence = (run[0], len(run))
            elif run[0] == fence[0] and len(run) >= fence[1] and not m.group(2).strip():
                fence = None
            continue
        if fence:
            continue
        # The header row only: a first column often holds the 同 of a ditto or a quoted answer.
        if (
            "|" in line
            and TABLE_SEPARATOR_RE.match(line)
            and i > 0
            and "|" in lines[i - 1]
        ):
            for cell in _cells(lines[i - 1]):
                out.extend(_header_findings(i, cell, tok, SplitMode.C))
        if not deck:
            continue
        heading = HEADING_RE.match(line)
        if SLIDE_RE.match(line):
            slides.append({"title": [], "other": False, "notes": False})
        elif not slides or slides[-1]["notes"]:
            continue
        elif heading and heading.group(2) == "Notes":
            slides[-1]["notes"] = True
        elif heading and len(heading.group(1)) == 3:
            slides[-1]["title"].append((i + 1, heading.group(2)))
        elif line.strip() and not re.fullmatch(
            r"(- )?\d+", line.strip()
        ):  # a page number is no content
            slides[-1]["other"] = True
    for s in slides:
        if not s["title"]:
            continue
        no, parts = s["title"][0][0], [t for _, t in s["title"]]
        excerpt, whole = " / ".join(parts), "".join(parts)
        # Four letters, or three in lower case, make a word (softmax, Thank You, ask);
        # ET, W1 and KPI are symbols. The thresholds are this skill's.
        if not JAPANESE_RE.search(whole) and not re.search(
            r"[A-Za-z]{4}|[a-z]{3}", " ".join(parts)
        ):
            out.append(finding(no, "title_symbol", excerpt))
        if len(parts) > 2:
            out.append(finding(no, "title_lines", excerpt, n=len(parts)))
        # A section or closing slide names its section in a noun phrase; a sentence
        # alone on a slide leaves the reader to guess what it is.
        ms = list(tok.tokenize(whole, SplitMode.C))
        body = strip_trailing_symbols(ms)
        sentence = bool(re.search("[、，]", whole)) or (
            body and _pos(body[-1])[0] in {"動詞", "助動詞", "形容詞"}
        )
        # A role word labels the slide when a colon, a は or the end follows it
        # (課題：…, 目標は…); the 問題 of 問題なく labels nothing. A closing line of
        # thanks says what its slide is too.
        role = "ありがとう" in whole or any(
            m.surface() in ROLE_WORDS
            and (
                k + 1 == len(ms)
                or _pos(ms[k + 1])[0] in {"補助記号", "空白"}
                or ms[k + 1].surface() == "は"
            )
            for k, m in enumerate(ms)
        )
        if not s["other"] and sentence and not role:
            out.append(finding(no, "title_only", excerpt))
    return out
