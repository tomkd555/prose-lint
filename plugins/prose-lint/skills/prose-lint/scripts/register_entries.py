"""register_entries.py - the rows of a register file and the entries register.py matches them with."""

from __future__ import annotations

import csv
import io
import sys

import regex
from register_markup import ascii_width

SEP = "\x1f"  # stands in for an escaped pipe while the row is split


def word_pattern(cell: str) -> str:
    """Return the regex of a plain-word cell: words split by 、, matched literally, any case.

    The words go through ascii_width, as the text they are matched against does.
    """
    alts = []
    for word in (
        ascii_width(w.strip().replace("\\、", "、"))
        for w in regex.split(r"(?<!\\)、", cell)
    ):
        if not word:
            continue
        alt = regex.escape(word)
        if regex.match(r"[A-Za-z]", word[0]):
            alt = "(?<![A-Za-z])" + alt
        if regex.match(r"[A-Za-z]", word[-1]):
            alt += "(?![A-Za-z])"
        alts.append(alt)
    return "(?i:" + "|".join(alts) + ")" if alts else ""


def csv_rows(text: str) -> tuple[list[tuple[list[str], str]], bool]:
    """Return the (cells, group) rows of a register in CSV form, and whether it holds plain words."""
    rows = []
    reader = csv.DictReader(io.StringIO(text))
    words = "Except" in (
        reader.fieldnames or []
    )  # a CSV headed Except holds plain words
    for r in reader:
        rows.append(
            (
                [
                    (r.get(k) or "").strip()
                    for k in ("Pattern", "Instead", "Except" if words else "Why")
                ],
                "",
            )
        )
    return rows, words


def table_rows(text: str) -> list[tuple[list[str], str]]:
    """Return the (cells, group) rows of a register written as Markdown tables."""
    rows = []
    group = ""  # the latest `## ` heading names the group of the rows under it
    for line in text.splitlines():
        t = line.strip()
        if t.startswith("## "):
            group = t[3:].strip()
        if not t.startswith("|"):
            continue
        cells = [
            c.strip().replace(SEP, "|")
            for c in t.replace("\\|", SEP).strip("|").split("|")
        ]
        if len(cells) >= 3:
            rows.append((cells, group))
    return rows


def build_entries(rows: list[tuple[list[str], str]], words: bool) -> list[dict]:
    """Compile each row into an entry, and skip the header, the rule line and a pattern that does not compile."""
    entries = []
    for cells, group in rows:
        if (
            not cells[0]
            or cells[0] == "Pattern"
            or regex.fullmatch(r":?-{3,}:?", cells[0])
        ):
            continue
        why, flags = cells[2], []
        if words:
            while m := regex.match(r"\s*(chat|quote|solo)(?:\s+|$)", why):
                flags.append(m.group(1))
                why = why[m.end() :]
            why = f"exception: {why.strip()}" if why.strip() else ""
        source = (
            word_pattern(cells[0])
            if words
            else regex.sub(r"\\([pP])\{Is", r"\\\1{In", cells[0])
        )
        if not source:
            continue
        if "solo" in flags:
            source = f"(?<![\\p{{Han}}\\p{{Katakana}}ー]){source}(?![\\p{{Han}}\\p{{Katakana}}ー])"
        try:
            rx = regex.compile(source)
        except regex.error as exc:
            print(
                f"warning: row skipped, pattern does not compile ({exc}): {cells[0]}",
                file=sys.stderr,
            )
            continue
        entries.append(
            {
                "pattern": cells[0],
                "regex": rx,
                "instead": cells[1],
                "why": why,
                "group": group,
                "flags": flags,
                "words": words,
            }
        )
    return entries
