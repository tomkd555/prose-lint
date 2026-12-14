"""touten_slots.py - the places in a sentence where touten.py finds a 読点 or a spot for one."""

from __future__ import annotations

from touten_text import CLOSE, COMMAS, END, chars_of
from touten_words import (
    CASE,
    CLAUSE_HEADS,
    COMPOUND,
    NI_HEADS,
    NOMINAL,
    OPENER_RE,
    REASON_HEADS,
)


def pos_of(m) -> tuple:
    return m.part_of_speech()


def slots(sent: str, tok, mode) -> list[dict]:
    """Return each place in a sentence where a 読点 stands, or could stand by one of the kinds counted.

    A row holds kind, word (the word that decides the kind), comma (True when a 読点 follows), at (the
    offset in `sent` of that 読点 or of the place it would take), pre and rest (the characters back to
    the 読点 before or the sentence start, and on to the next 読点 or the sentence end), and length.
    Kinds: opener, conj, topic, scene, clause (場合は, するには), case, and for a 読点 of no other kind
    joint, noun and other. A case row also says whether its に or から closes an adverbial phrase
    (adverbial).
    """
    ms = list(tok.tokenize(sent, mode))
    is_comma = [pos_of(m)[1] == "読点" and m.surface() in COMMAS for m in ms]
    body = [
        i
        for i, m in enumerate(ms)
        if pos_of(m)[0] != "空白" and (is_comma[i] or pos_of(m)[0] != "補助記号")
    ]
    comma_at = [m.begin() for m, c in zip(ms, is_comma) if c]
    first = next((i for i in body if not is_comma[i]), None)
    if first is None:
        return []
    length = chars_of(sent)
    stop = len(sent.rstrip(END + " 　"))
    opener = OPENER_RE.match(sent[ms[first].begin() :])
    opener_end = ms[first].begin() + opener.end() if opener else None
    rows: list[dict] = []

    def add(kind: str, word: str, i: int) -> None:
        end = ms[i].end()
        comma = i + 1 < len(ms) and is_comma[i + 1]
        before = [c for c in comma_at if c < end]
        after = [c for c in comma_at if c > end]
        rows.append(
            {
                "kind": kind,
                "word": word,
                "comma": comma,
                "at": end,
                "length": length,
                "pre": end - (before[-1] + 1 if before else ms[first].begin()),
                "rest": max((after[0] if after else stop) - end - comma, 0),
            }
        )

    for i in body:
        if is_comma[i]:
            continue
        found = kind_of(ms, i, first, is_comma, opener, opener_end)
        if found is None:
            continue
        add(*found, i)
        if found[0] == "case":
            rows[-1].update(case_flags(ms, i))
    return rows


def kind_of(
    ms: list, i: int, first: int, is_comma: list[bool], opener, opener_end
) -> tuple[str, str] | None:
    """Return (kind, word) for the token ms[i], or None when it marks no place."""
    m, pos = ms[i], pos_of(ms[i])
    surf = m.surface()
    prev = ms[i - 1] if i else None
    ppos = pos_of(prev) if prev is not None else ("",) * 6
    nxt = ms[i + 1] if i + 1 < len(ms) else None
    npos = pos_of(nxt) if nxt is not None else ("",) * 6
    comma = i + 1 < len(ms) and is_comma[i + 1]
    after_noun = ppos[0] in NOMINAL or (
        ppos[0] == "補助記号" and prev is not None and prev.surface() in CLOSE
    )
    if (
        opener_end is not None
        and m.end() == opener_end
        and (comma or npos[0] not in {"助詞", "助動詞", "接尾辞"})
    ):
        return "opener", opener.group()
    if opener_end is not None and m.end() <= opener_end:
        return None  # inside the opening word: the が of ところが is no case particle
    if i == first and pos[0] == "接続詞":
        return "opener", m.normalized_form()
    if pos[0] == "接続詞":
        return "conj", m.normalized_form()
    if pos[0] == "助詞" and pos[1] == "係助詞" and surf == "は" and prev is not None:
        return topic_kind(ms, i, after_noun, comma)
    if pos[0] == "助詞" and pos[1] == "係助詞" and surf == "も" and ppos[0] in NOMINAL:
        return "topic", "も"
    if pos[0] == "助詞" and pos[1] == "格助詞" and surf in CASE and after_noun:
        if nxt is not None and (surf, nxt.dictionary_form()) in COMPOUND:
            return None
        if npos[0] == "助詞" and npos[1] in {"係助詞", "副助詞"}:
            return None  # では, には, とも: the place is after the second particle
        return "case", surf
    if comma:
        if (pos[0] == "助詞" and pos[1] == "接続助詞") or (
            pos[0] in {"動詞", "形容詞", "助動詞"} and pos[5].startswith("連用形")
        ):
            return "joint", surf
        if pos[0] in NOMINAL:
            return "noun", surf
        return "other", surf
    return None


def topic_kind(
    ms: list, i: int, after_noun: bool, comma: bool
) -> tuple[str, str] | None:
    """Return (kind, word) for the は at ms[i]: clause, topic or scene; None when no 読点 follows and it is no topic."""
    prev = ms[i - 1]
    ppos = pos_of(prev)
    compound = (
        i >= 3
        and prev.surface() == "て"
        and (ms[i - 3].surface(), ms[i - 2].dictionary_form()) in COMPOUND
    )
    if after_noun and prev.surface() in CLAUSE_HEADS:
        return "clause", prev.surface() + "は"
    if after_noun or (ppos[0] == "助詞" and ppos[1] == "準体助詞"):
        return "topic", "は"
    if ppos[0] == "助詞" and (ppos[1] == "格助詞" or compound):
        head = ms[i - 2] if i >= 2 else None
        framed = compound or (
            head is not None and (pos_of(head)[0] in NOMINAL or head.surface() in CLOSE)
        )
        if not framed or head.surface() in CLAUSE_HEADS | {"ため"}:
            return "clause", prev.surface() + "は"  # 場合には、 するには、
        return "scene", prev.surface() + "は"
    if comma:
        return "other", "は"
    return None


def case_flags(ms: list, i: int) -> dict:
    """Return the after_bracket and adverbial flags of the case particle at ms[i]."""
    prev, surf = ms[i - 1], ms[i].surface()
    return {
        "after_bracket": pos_of(prev)[0] == "補助記号",
        "adverbial": (surf == "に" and adverbial(ms, i))
        or (surf == "から" and prev.surface() in REASON_HEADS),
    }


def adverbial(ms: list, i: int) -> bool:
    """True when the noun + に at ms[i] works as an adverb, a date or a clause's end: ために, 最後に, 2020年に, …を対象に."""
    prev = ms[i - 1]
    p = pos_of(prev)
    if (
        p[2] in {"副詞可能", "助数詞可能"}
        or "形状詞" in p[2]
        or p[1] == "数詞"
        or (p[0] == "接尾辞" and p[1] != "名詞的")
    ):
        return True
    if prev.surface() in NI_HEADS:
        return True
    j = i - 2
    while j >= 0 and pos_of(ms[j])[0] in NOMINAL | {"接頭辞"}:
        j -= 1
    return j >= 0 and ms[j].surface() == "を"
