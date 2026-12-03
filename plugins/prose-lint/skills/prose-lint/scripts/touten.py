# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "sudachipy==0.7.0",
#     "sudachidict-core==20261015",
# ]
# ///
"""touten.py - take out the 読点 a business writer leaves out, by a fixed table and with no rewording.

    uv run touten.py [--json] <file>          list the 読点 the table takes out, and change nothing
    uv run touten.py --fix [--json] <file>    take them out of the file and print the same list

The other layers hand a passage back to be rewritten. This one edits by itself, because its edit
is the deletion of one character and its ground is a count: where a 読点 stands, by the part of
speech before it, and how often the writers of everyday business documents put one there. The same
file gives the same result on every run; sudachipy and its dictionary are pinned above for that.

What comes out (references/touten-japanese.md has the counts behind each row):

    case    a 読点 right after the 格助詞 を, が, から or と that follows a noun, in a sentence of
            under 60 characters: 「応答時間が、夕方に悪化しています。」
    topic   a 読点 after a topic's は when under 12 characters follow before the next 読点 or the
            end of the sentence: 「原因は、設定の誤りです。」
    conj    a 読点 right after 及び, 並びに, 又は, 若しくは, かつ, あるいは or ないし inside a sentence

What never comes out: a 読点 after a 接続助詞 or a 連用中止 (…が、 …し、 …ので、), between the items
of a list, after a word that opens the sentence (また、 そのため、 現在、), after では, には or
については, after に or で, and any 読点 inside code, a table, a heading, a quotation, 「」 or a
parenthesis. A sentence that holds the same pattern twice (AはX、BはY) is left as it is.

Every deletion is checked before it is kept: the words on both sides of the 読点 must still be cut
the same way by the morphological analysis once it is gone (「この先、生きのこる」 would become
先生), no two kanji may meet across the gap, and the text with every 読点 removed must be the same before and after. The script inserts
nothing and moves nothing.

--json prints {"file", "commas", "per_1000", "per_1000_after", "removed": [{"line", "kind", "word",
"excerpt", "reason"}], "fixed"}. Exit code 0; 1 on an input error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CASE_SENTENCE_CHARS = 60  # under this, the business documents hold a 読点 after を, が, から, と in 2 of 602 places
TOPIC_REST_CHARS = 12  # under this many characters after は、 they hold the 読点 in 23 of 105 places
CASE_PARTICLES = {"を", "が", "から", "と"}
# By sudachi's normalized form; Iwasaki (2018) counts a 読点 after these in 30 of 1,135 places.
MID_CONJUNCTIONS = {"及び", "並びに", "又は", "若しくは", "且つ", "或いは", "乃至"}
# Commas to 1,000 characters, the median document of each kind (references/touten-japanese.md, section 2).
BUSINESS_PER_1000 = (21, 28)
MINISTRY_PER_1000 = 35

FENCE = re.compile(r"^\s*(```|~~~)")
SKIP_LINE = re.compile(r"^\s*(?:#{1,6}\s|>|\||<[!/a-zA-Z]|[-=*_]{3,}\s*$|\[[^\]]+\]:\s)")
LIST = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?")
FRONT = re.compile(r"\A﻿?---\r?\n.*?\n---\r?\n", re.DOTALL)
KANA = re.compile(r"[ぁ-ゖ]")
KANJI = re.compile(r"[一-鿿々〆]")
# What a mask hides: its 読点 are someone else's, or belong to a notation.
INLINE = re.compile(
    r"`[^`\n]*`"                      # code
    r"|https?://[^\s）)」』>]+"         # a URL
    r"|「[^「」\n]*」|『[^『』\n]*』"     # a quotation or a title
    r"|（[^（）\n]*）|\([^()\n]*\)"     # a parenthesis
    r"|［[^［］\n]*］|【[^【】\n]*】"
)
MASK = "Ｘ"  # a full-width letter: sudachi reads a run of it as one noun
OPEN = "「『（(［【"
CLOSE = "）)」』】］"
END = "。！？!?"
COMMAS = "、，"

# Words that open a sentence by tying it to the one before or by setting its time, beyond what
# sudachi tags 接続詞. A 読点 after one is the writer's to keep.
OPENERS = (
    "そのため", "このため", "その結果", "この結果", "そこで", "それゆえ", "その上で", "そのうえで", "これにより", "これによって",
    "一方で", "その一方で", "他方", "反対に", "逆に", "むしろ", "とはいえ", "それでも", "ところが", "加えて", "併せて", "あわせて",
    "同様に", "言い換えると", "具体的には", "実際には", "というのも", "このように", "こうして", "いずれにせよ", "その後", "その際",
    "このうち", "そのうち", "なかでも", "中でも", "とりわけ", "まず", "次に", "最後に", "続いて", "さらに", "特に", "例えば", "たとえば",
    "実際", "実は", "現在", "今回", "今後", "当面", "従来", "近年", "最近", "本日", "当日", "以上", "以下",
)
OPENER_RE = re.compile(r"^(?:" + "|".join(sorted(OPENERS, key=len, reverse=True)) + r")")
# 格助詞 + verb that works as one particle: について, に対して, として, によって, において.
COMPOUND = {("に", "つく"), ("に", "関する"), ("に", "対する"), ("に", "おく"), ("に", "よる"), ("に", "とる"), ("に", "当たる"),
            ("に", "あたる"), ("に", "伴う"), ("に", "従う"), ("に", "基づく"), ("に", "向ける"), ("と", "する"), ("を", "通ずる"),
            ("を", "通じる"), ("を", "巡る"), ("を", "めぐる"), ("を", "もつ"), ("を", "持つ"), ("に", "際する"), ("に", "応ずる"), ("に", "応じる")}
CASE = {"が", "を", "に", "で", "と", "へ", "から", "より", "まで"}
NOMINAL = {"名詞", "代名詞", "接尾辞"}
# The order of deletion in a sentence. A 読点 after a case particle goes first; the topic's 読点 is
# then measured against what is left, so 「一つは、顧客メモが、途中で壊れていたことです。」 keeps the first.
ORDER = (("case", "conj"), ("topic",))
REASONS = {
    "case": "格助詞「{word}」の直後。60字未満の文では、企業文書はここに読点を打たない",
    "topic": "主題「は」の直後で、続きが{rest}字。続きが12字未満のとき、企業文書の8割は読点を打たない",
    "conj": "文中の「{word}」の直後。並列の接続詞の後に読点は打たない",
}


def tokenizer():
    from sudachipy import Dictionary

    return Dictionary().tokenizer()


def _pos(m) -> tuple:
    return m.part_of_speech()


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


def slots(sent: str, tok, mode) -> list[dict]:
    """Return each place in a sentence where a 読点 stands, or could stand by one of the kinds counted.

    A row holds kind, word (the word that decides the kind), comma (True when a 読点 follows), at (the
    offset in `sent` of that 読点 or of the place it would take), pre and rest (the characters back to
    the 読点 before or the sentence start, and on to the next 読点 or the sentence end), and length.
    Kinds: opener, conj, topic, scene, case, and for a 読点 of no other kind joint, noun and other.
    """
    ms = list(tok.tokenize(sent, mode))
    is_comma = [_pos(m)[1] == "読点" and m.surface() in COMMAS for m in ms]
    body = [i for i, m in enumerate(ms) if _pos(m)[0] != "空白" and (is_comma[i] or _pos(m)[0] != "補助記号")]
    comma_at = [m.begin() for m, c in zip(ms, is_comma) if c]
    first = next((i for i in body if not is_comma[i]), None)
    if first is None:
        return []
    length = chars_of(sent)
    stop = len(sent.rstrip(END + " 　"))
    opener = OPENER_RE.match(sent[ms[first].begin():])
    opener_end = ms[first].begin() + opener.end() if opener else None
    rows: list[dict] = []

    def add(kind: str, word: str, i: int) -> None:
        end = ms[i].end()
        comma = i + 1 < len(ms) and is_comma[i + 1]
        before = [c for c in comma_at if c < end]
        after = [c for c in comma_at if c > end]
        rows.append({
            "kind": kind, "word": word, "comma": comma, "at": end, "length": length,
            "pre": end - (before[-1] + 1 if before else ms[first].begin()),
            "rest": max((after[0] if after else stop) - end - comma, 0),
        })

    for i in body:
        if is_comma[i]:
            continue
        m, pos = ms[i], _pos(ms[i])
        surf = m.surface()
        prev = ms[i - 1] if i else None
        ppos = _pos(prev) if prev is not None else ("",) * 6
        nxt = ms[i + 1] if i + 1 < len(ms) else None
        npos = _pos(nxt) if nxt is not None else ("",) * 6
        comma = i + 1 < len(ms) and is_comma[i + 1]
        after_noun = ppos[0] in NOMINAL or (ppos[0] == "補助記号" and prev is not None and prev.surface() in CLOSE)
        if opener_end is not None and m.end() == opener_end and (comma or npos[0] not in {"助詞", "助動詞", "接尾辞"}):
            add("opener", opener.group(), i)
        elif opener_end is not None and m.end() <= opener_end:
            continue  # inside the opening word: the が of ところが is no case particle
        elif i == first and pos[0] == "接続詞":
            add("opener", m.normalized_form(), i)
        elif pos[0] == "接続詞":
            add("conj", m.normalized_form(), i)
        elif pos[0] == "助詞" and pos[1] == "係助詞" and surf == "は" and prev is not None:
            compound = i >= 3 and prev.surface() == "て" and (ms[i - 3].surface(), ms[i - 2].dictionary_form()) in COMPOUND
            if after_noun:
                add("topic", "は", i)
            elif ppos[0] == "助詞" and (ppos[1] == "格助詞" or compound):
                add("scene", prev.surface() + "は", i)
            elif comma:
                add("other", "は", i)
        elif pos[0] == "助詞" and pos[1] == "格助詞" and surf in CASE and after_noun:
            if nxt is not None and (surf, nxt.dictionary_form()) in COMPOUND:
                continue
            if npos[0] == "助詞" and npos[1] in {"係助詞", "副助詞"}:
                continue  # では, には, とも: the place is after the second particle
            add("case", surf, i)
            rows[-1]["after_bracket"] = ppos[0] == "補助記号"
        elif comma:
            if (pos[0] == "助詞" and pos[1] == "接続助詞") or (pos[0] in {"動詞", "形容詞", "助動詞"} and pos[5].startswith("連用形")):
                add("joint", surf, i)
            elif pos[0] in NOMINAL:
                add("noun", surf, i)
            else:
                add("other", surf, i)
    return rows


def decide(rows: list[dict], kinds: tuple[str, ...]) -> list[dict]:
    """Return the rows of one sentence, among `kinds`, whose 読点 the table takes out."""
    held = [r for r in rows if r["comma"]]
    out = []
    for r in held:
        if r["kind"] not in kinds:
            continue
        same = sum(1 for x in held if x["kind"] == r["kind"] and x["word"] == r["word"])
        if same > 1:
            continue  # AはX、BはY: a pair set side by side keeps its 読点
        if r["kind"] == "case" and r["word"] in CASE_PARTICLES and r["length"] < CASE_SENTENCE_CHARS:
            if r["word"] == "と" and r.get("after_bracket"):
                continue  # 「…」と、 closes a quotation
            out.append(r)
        elif r["kind"] == "topic" and r["rest"] < TOPIC_REST_CHARS:
            out.append(r)
        elif r["kind"] == "conj" and r["word"] in MID_CONJUNCTIONS:
            out.append(r)
    return out


def _cut(sent: str, tok, mode) -> list[tuple[str, str]]:
    return [(m.surface(), _pos(m)[0]) for m in tok.tokenize(sent, mode) if not (_pos(m)[1] == "読点" and m.surface() in COMMAS)]


def _without(sent: str, ats: list[int]) -> str:
    drop = set(ats)
    return "".join(ch for k, ch in enumerate(sent) if k not in drop)


def _same_cut(sent: str, ats: list[int], tok, mode) -> bool:
    """True when the words are cut the same way with the 読点 at `ats` gone, and no two kanji meet."""
    if any(0 < at < len(sent) - 1 and KANJI.match(sent[at - 1]) and KANJI.match(sent[at + 1]) for at in ats):
        return False
    return _cut(sent, tok, mode) == _cut(_without(sent, ats), tok, mode)


def plan(text: str, tok=None) -> tuple[list[dict], int, int]:
    """Return one pass of deletions for `text`, its count of 読点 in running prose, and that prose's length.

    A sentence gives up one group of ORDER in a pass. The topic's 読点 is judged on the next pass, by
    the distance to the 読点 that are left.
    """
    from sudachipy import SplitMode

    tok = tok or tokenizer()
    mode = SplitMode.C
    removed: list[dict] = []
    commas = length = 0
    for par, offs in paragraphs(text):
        for a, b in sentences(par):
            sent = par[a:b]
            commas += sum(sent.count(c) for c in COMMAS)
            length += len(re.sub(r"\s", "", sent))
            rows = slots(sent, tok, mode)
            picks: list[dict] = []
            for kinds in ORDER:
                picks = [r for r in decide(rows, kinds) if _same_cut(sent, [r["at"]], tok, mode)]
                if len(picks) > 1 and not _same_cut(sent, [r["at"] for r in picks], tok, mode):
                    picks = picks[:1]
                if picks:
                    break
            for r in picks:
                o = offs[a + r["at"]]
                raw = "".join(text[k] for k in offs[a:b])
                at = r["at"]
                removed.append({
                    "offset": o, "line": text.count("\n", 0, o) + 1, "kind": r["kind"], "word": r["word"],
                    "excerpt": raw[max(0, at - 14):at] + "【" + raw[at] + "】" + raw[at + 1:at + 13],
                    "reason": REASONS[r["kind"]].format(word=r["word"], rest=r["rest"]),
                })
    return removed, commas, length


def apply(text: str, removed: list[dict]) -> str:
    drop = {r["offset"] for r in removed}
    if any(text[o] not in COMMAS for o in drop):
        raise ValueError("a planned deletion is not a 読点")
    return "".join(ch for k, ch in enumerate(text) if k not in drop)


def fix(text: str, tok=None) -> tuple[str, list[dict], int, int]:
    """Return the fixed text, every deletion made, and the count of 読点 and the prose length before.

    The passes repeat until one finds nothing, each taking out at least one 読点, so `fix(fix(t))`
    equals `fix(t)`.
    """
    tok = tok or tokenizer()
    done: list[dict] = []
    commas = length = None
    while True:
        removed, c, n = plan(text, tok)
        if commas is None:
            commas, length = c, n
        if not removed:
            break
        after = apply(text, removed)
        strip = str.maketrans("", "", COMMAS)
        if after.translate(strip) != text.translate(strip):
            raise ValueError("the text changed beyond its 読点")
        done += removed
        text = after
    done.sort(key=lambda r: r["line"])
    return text, done, commas or 0, length or 0


def report(path: str, removed: list[dict], commas: int, length: int, fixed: bool) -> dict:
    rate = round(commas * 1000 / length, 1) if length else 0.0
    left = length - len(removed)
    after = round((commas - len(removed)) * 1000 / left, 1) if left else 0.0
    return {"file": path, "commas": commas, "per_1000": rate, "per_1000_after": after, "fixed": fixed,
            "removed": [{k: r[k] for k in ("line", "kind", "word", "excerpt", "reason")} for r in removed]}


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Take out the 読点 a business writer leaves out.")
    ap.add_argument("file")
    ap.add_argument("--fix", action="store_true", help="edit the file; without it the file is only read")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    path = Path(args.file)
    try:
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"touten: {e}", file=sys.stderr)
        return 1
    if args.fix:
        fixed, removed, commas, length = fix(text)
        if fixed != text:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(fixed)
    else:
        _, removed, commas, length = fix(text)
    out = report(str(path), removed, commas, length, args.fix)
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    verb = "took out" if args.fix else "would take out"
    lo, hi = BUSINESS_PER_1000
    print(f"touten: {verb} {len(removed)} of {commas} 読点; {out['per_1000']} to 1,000 characters"
          + (f", {out['per_1000_after']} after" if removed else "")
          + f" (business documents {lo} to {hi}, ministries {MINISTRY_PER_1000})")
    for r in out["removed"]:
        print(f"L{r['line']} {r['kind']} {r['excerpt']} — {r['reason']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
