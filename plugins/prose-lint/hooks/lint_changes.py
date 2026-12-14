"""lint_changes.py - the lines a structuredPatch changed, for lint.py's file hook."""

from __future__ import annotations

import register

# A line ending in one of these ends its sentence, so the next line starts a new one.
SENTENCE_END = ("。", "．", ".", "!", "?", "！", "？", ">", "|")


def patch_lines(response: dict, content: str):
    """Return the lines a structuredPatch added, or None when there is no patch to read."""
    if response.get("type") != "create" and "structuredPatch" in response:
        return changed_lines(response["structuredPatch"], content.replace("\r\n", "\n"))
    # a new file, or a Claude Code that sends no patch: report the whole file
    return None


def continues(prev: str, line: str) -> bool:
    """True when `line` carries on a sentence that `prev` started."""
    return (
        bool(prev.strip())
        and not prev.rstrip().endswith(SENTENCE_END)
        and not (
            register.LIST_ITEM.match(line) or line.lstrip().startswith(("#", "|", "<"))
        )
    )


def changed_lines(patch: list[dict], text: str) -> set[int]:
    """Return the lines a structuredPatch added, from the line their sentence starts on.

    textlint and the register report a sentence at its first line, which can sit above the
    added line when the paragraph is hard-wrapped.
    """
    added = set()
    for hunk in patch:
        n = hunk["newStart"]
        for line in hunk["lines"]:
            if line.startswith("+"):
                added.add(n)
            if line[:1] in (" ", "+"):
                n += 1
    rows = text.split("\n")
    lines = set()
    for n in added:
        start = n
        while start > 1 and continues(rows[start - 2], rows[start - 1]):
            start -= 1
        lines.update(range(start, n + 1))
    return lines
