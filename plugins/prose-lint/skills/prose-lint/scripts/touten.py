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

What comes out (references/touten-japanese.md has the counts behind each row). "Before" counts the
characters back to the 読点 before or the sentence start, "after" on to the next 読点 or the end:

    case    a 読点 right after the 格助詞 を, が, から, と, に or へ that follows a noun, unless 25
            characters or more stand before and 20 or more after: 「応答時間が、夕方に悪化しています。」
    topic   a 読点 after a topic's は or a noun's も when under 12 characters come after, or under 25
            after a topic of under 16: 「原因は、設定の誤りです。」
    scene   a 読点 after では, には, については and their kin when under 16 characters come after
    conj    a 読点 right after 及び, 並びに, 又は, 若しくは, かつ, あるいは or ないし inside a sentence

What never comes out: a 読点 after a 接続助詞 or a 連用中止 (…が、 …し、 …ので、 …と、), between the
items of a list, after a word that opens the sentence (また、 そのため、 現在、), after で, after a に
that closes an adverb, a date or a clause (ために、 2020年に、 …を対象に、), after …ことから、, after
場合は、 and とは、, and any 読点 inside code, a table, a heading, a quotation, 「」 or a parenthesis.
A sentence that holds the same pattern twice (AはX、BはY) is left as it is.

Every deletion is checked before it is kept: the words on both sides of the 読点 must still be cut
the same way by the morphological analysis once it is gone (「この先、生きのこる」 would become
先生), no two kanji may meet across the gap, and the text with every 読点 removed must be the same
before and after. The script inserts nothing and moves nothing.

A sentence that holds 4 読点 or more once those are out is heavy, and the script lists it after the
deletions. The table has no row for it: the sentence goes back to the writer, who splits it or sets
its parallel items in a list (references/touten-japanese.md, section 2.4).

--json prints {"file", "commas", "per_1000", "per_1000_after", "heavy": [{"line", "commas", "chars",
"excerpt"}], "removed": [{"line", "kind", "word", "excerpt", "reason"}], "fixed"}. Exit code 0; 1 on
an input error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from touten_slots import pos_of, slots  # noqa: E402
from touten_text import COMMAS, KANJI, paragraphs, sentences  # noqa: E402
from touten_words import ORDER, REASONS  # noqa: E402

# A 読点 after a case particle stays where both sides are long: this many characters or more back to
# the 読点 before (or the sentence start) and on to the next (or the sentence end). Short of that the
# business documents hold one in 36 of 2,737 places; where both are long, in 21 of 124.
CASE_PRE_CHARS = 25
CASE_REST_CHARS = 20
CASE_PARTICLES = {"を", "が", "から", "と", "に", "へ"}
# A 読点 after a topic stays where 25 characters or more follow, or 12 or more after a topic of 16 or
# more. The business documents hold one in 23 of 109 topics with under 12 to follow, and in 42 of 90
# short topics with 12 to 24; in the places that stay, in 167 of 239.
TOPIC_REST_CHARS = 12
TOPIC_REST_LONG = 25
TOPIC_PRE_CHARS = 16
SCENE_REST_CHARS = 16  # では, には, については: under this many characters to follow, 12 of 34 hold a 読点
# By sudachi's normalized form; Iwasaki (2018) counts a 読点 after these in 30 of 1,135 places.
MID_CONJUNCTIONS = {"及び", "並びに", "又は", "若しくは", "且つ", "或いは", "乃至"}
# Commas to 1,000 characters, the median document of each kind (references/touten-japanese.md, section 2).
BUSINESS_PER_1000 = (21, 28)
MINISTRY_PER_1000 = 35
# textlint's technical-writing preset allows 3 読点 to a sentence. Under 90 characters, the reports and
# technical documents counted hold this many in 5 of 284 sentences (references/touten-japanese.md, 2.4).
HEAVY_COMMAS = 4


def tokenizer():
    from sudachipy import Dictionary

    return Dictionary().tokenizer()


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
        if r["kind"] == "case" and r["word"] in CASE_PARTICLES:
            if r["word"] == "と" and r.get("after_bracket"):
                continue  # 「…」と、 closes a quotation
            if r.get("adverbial"):
                continue  # ために、 最後に、 …を対象に、 …ことから、
            if r["pre"] >= CASE_PRE_CHARS and r["rest"] >= CASE_REST_CHARS:
                continue
            out.append(r)
        elif r["kind"] == "topic":
            if r["rest"] < TOPIC_REST_CHARS or (
                r["rest"] < TOPIC_REST_LONG and r["pre"] < TOPIC_PRE_CHARS
            ):
                out.append(r)
        elif (
            r["kind"] == "scene"
            and r["word"] != "とは"
            and r["rest"] < SCENE_REST_CHARS
        ):
            out.append(r)  # とは、 opens a definition and stays
        elif r["kind"] == "conj" and r["word"] in MID_CONJUNCTIONS:
            out.append(r)
    return out


def _cut(sent: str, tok, mode) -> list[tuple[str, str]]:
    return [
        (m.surface(), pos_of(m)[0])
        for m in tok.tokenize(sent, mode)
        if not (pos_of(m)[1] == "読点" and m.surface() in COMMAS)
    ]


def _without(sent: str, ats: list[int]) -> str:
    drop = set(ats)
    return "".join(ch for k, ch in enumerate(sent) if k not in drop)


def _same_cut(sent: str, ats: list[int], tok, mode) -> bool:
    """True when the words are cut the same way with the 読点 at `ats` gone, and no two kanji meet."""
    if any(
        0 < at < len(sent) - 1
        and KANJI.match(sent[at - 1])
        and KANJI.match(sent[at + 1])
        for at in ats
    ):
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
                picks = [
                    r
                    for r in decide(rows, kinds)
                    if _same_cut(sent, [r["at"]], tok, mode)
                ]
                if len(picks) > 1 and not _same_cut(
                    sent, [r["at"] for r in picks], tok, mode
                ):
                    picks = picks[:1]
                if picks:
                    break
            for r in picks:
                o = offs[a + r["at"]]
                raw = "".join(text[k] for k in offs[a:b])
                at = r["at"]
                removed.append(
                    {
                        "offset": o,
                        "line": text.count("\n", 0, o) + 1,
                        "kind": r["kind"],
                        "word": r["word"],
                        "excerpt": raw[max(0, at - 14) : at]
                        + "【"
                        + raw[at]
                        + "】"
                        + raw[at + 1 : at + 13],
                        "reason": REASONS[r["kind"]].format(
                            word=r["word"], rest=r["rest"], pre=r["pre"]
                        ),
                    }
                )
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


def heavy_sentences(text: str) -> list[dict]:
    """Return the sentences of running prose that hold HEAVY_COMMAS 読点 or more, in the order of the text.

    Each row is {"line", "commas", "chars", "excerpt"}: the line the sentence starts on, its count of
    読点, its length without spaces and its first characters.
    """
    rows = []
    for par, offs in paragraphs(text):
        for a, b in sentences(par):
            n = sum(par[a:b].count(c) for c in COMMAS)
            if n >= HEAVY_COMMAS:
                raw = "".join(text[k] for k in offs[a:b]).strip()
                rows.append(
                    {
                        "line": text.count("\n", 0, offs[a]) + 1,
                        "commas": n,
                        "chars": len(re.sub(r"\s", "", raw)),
                        "excerpt": raw[:24],
                    }
                )
    return rows


def report(
    path: str,
    removed: list[dict],
    commas: int,
    length: int,
    fixed: bool,
    heavy: list[dict] | None = None,
) -> dict:
    rate = round(commas * 1000 / length, 1) if length else 0.0
    left = length - len(removed)
    after = round((commas - len(removed)) * 1000 / left, 1) if left else 0.0
    return {
        "file": path,
        "commas": commas,
        "per_1000": rate,
        "per_1000_after": after,
        "heavy": heavy or [],
        "fixed": fixed,
        "removed": [
            {k: r[k] for k in ("line", "kind", "word", "excerpt", "reason")}
            for r in removed
        ],
    }


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(
        description="Take out the 読点 a business writer leaves out."
    )
    ap.add_argument("file")
    ap.add_argument(
        "--fix",
        action="store_true",
        help="edit the file; without it the file is only read",
    )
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
        fixed, removed, commas, length = fix(text)
    out = report(str(path), removed, commas, length, args.fix, heavy_sentences(fixed))
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    verb = "took out" if args.fix else "would take out"
    lo, hi = BUSINESS_PER_1000
    print(
        f"touten: {verb} {len(removed)} of {commas} 読点; {out['per_1000']} to 1,000 characters"
        + (f", {out['per_1000_after']} after" if removed else "")
        + f" (business documents {lo} to {hi}, ministries {MINISTRY_PER_1000})"
    )
    for r in out["removed"]:
        print(f"L{r['line']} {r['kind']} {r['excerpt']} — {r['reason']}")
    for h in out["heavy"]:
        print(
            f"L{h['line']} heavy {h['excerpt']}… — {h['commas']} 読点 in a sentence of {h['chars']} characters"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
