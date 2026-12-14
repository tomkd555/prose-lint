# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "sudachipy>=0.6.8",
#     "sudachidict-core>=20240409",
# ]
# ///
"""koyobun.py - Japanese style checks that need morphology.

textlint and the vocabulary register work on surface strings. The checks here
turn on parts of speech, so this script tokenises with sudachipy and reports
each suspicion with a line number. Every hit is a suspicion; the ruling belongs
to the caller.

Checks (id - rule). The first four paraphrase items of 「公用文作成の考え方」
(文化審議会建議, 2022-01-07); the other five are house rules, three of them
with the item of the 建議 they lean on.
    passive          use the passive sparingly (Ⅲ-3 ケ)
    clause_chain     avoid long chains of conjunctive particles and continuative forms, 3 or more (Ⅲ-3 カ)
    comma_chain      house rule: clauses strung on 読点 (Aし、Bして、Cする), 2 or more clause-closing 読点 (after Ⅲ-3 カ)
    kanji_suru       limit verbs made of one kanji and する (Ⅱ-8)
    etc              use 等 and など with care (Ⅱ-5 イ)
    ga_conjunction   house rule: every conjunctive が, for the reader to keep the contrastive ones (after Ⅲ-3 カ)
    sasete_itadaku   house rule: させていただく where no permission is being asked (after Ⅱ-6 ウ)
    nominal_ending   house rule: 体言止め in body sentences (after JTF style guide 1.1.2/1.1.3)
    negated_predicate house rule: the sentence's final predicate is negated

Five more read the parts the sentence checks mask: the header row of each
Markdown table, and the slides of a deck that pptx_text.py wrote
(`## Slide <n>` sections). The table rules follow the
header guidance of the Microsoft Writing Style Guide and the WordPress
documentation style guide; the title rules follow 「公用文作成の考え方」 Ⅲ-2
on 標題 and 見出し, and Garner and Alley (2013) on two-line slide headlines.
    table_deixis     a column header opens with a demonstrative or a referring word (その確率, 上記の値);
                     その他, これまで and これから stay
    table_particle   a column header ends in が, を, に or の and runs on into its cells
    title_symbol     a slide title holds no Japanese word, no Latin word of 4 letters and no lower-case
                     word of 3 (ET, W1, KPI); the thresholds are this skill's
    title_lines      a slide title runs over 2 lines in the extract
    title_only       a slide holds only its title and at most a page number, the title is a sentence
                     (a 読点, or a predicate at its end), and it has no word for the slide's role from
                     this skill's list (課題, 例題, 問題, 目標, まとめ, 要点, 目次, 結論) and no line of thanks

With --academic, two more checks list the spoken forms that a surface regex
cannot tell from ordinary verbs (使って, したがって, もたらす). Both come from
the table of 話し言葉的 words in 柏野ほか (2016), 言語処理学会第22回年次大会
P18-1; references/academic-japanese.md cites the rest.
    tte              って as a particle (この手法って, 来るって言った)
    tara             たら/だら, the conditional of た (上げたら, 読んだら)

Usage:
    uv run koyobun.py [--academic] [--json] <file>
    uv run koyobun.py --nj-dir      # print the natural-japanese scripts directory

Sentence splitting and Markdown masking come from natural-japanese's textcore.py,
so a sentence here is the same sentence lint.py sees. natural-japanese
(https://github.com/coji/natural-japanese, MIT) ships with this skill in
vendor/natural-japanese; NATURAL_JAPANESE_SCRIPTS, when set, names another copy
of its scripts directory. Headings, list items, tables,
quotes and code are masked there, which is what makes nominal_ending a body-only
check. In a deck extract the `- ` items hold the slide text, so they are read as
body text, and nominal_ending stays silent on them.

Exit code 0 on any number of findings; 1 on an input error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path


def find_textcore_dir() -> Path | None:
    env = os.environ.get("NATURAL_JAPANESE_SCRIPTS")
    candidates = [Path(env)] if env else []
    candidates.append(
        Path(__file__).resolve().parent.parent / "vendor/natural-japanese/scripts"
    )
    return next((c for c in candidates if (c / "textcore.py").is_file()), None)


TEXTCORE_DIR = find_textcore_dir()
if TEXTCORE_DIR is None:
    print(
        "error: vendor/natural-japanese/scripts/textcore.py is missing; reinstall prose-lint or set NATURAL_JAPANESE_SCRIPTS",
        file=sys.stderr,
    )
    sys.exit(1)
sys.path.insert(0, str(TEXTCORE_DIR))
try:
    from textcore import (  # noqa: E402
        get_tokenizer,
        iter_lines_with_no,
        mask_markdown_structure,
        read_source_file,
        split_sentences_with_lines,
        strip_trailing_symbols,
    )
except ImportError as exc:  # the marketplace clone is gone or moved
    print(
        f"error: textcore.py could not be imported from {TEXTCORE_DIR}: {exc}",
        file=sys.stderr,
    )
    sys.exit(1)

from koyobun_structure import SLIDE_RE, structure_findings  # noqa: E402
from koyobun_words import (  # noqa: E402
    COMPOUND_PARTICLES,
    KANJI_SURU_ALLOW,
    KANJI_SURU_RE,
    NEGATORS,
    finding,
)

CHAIN_THRESHOLD = 3
COMMA_CHAIN_THRESHOLD = 2
# What can follow a sentence's predicate: a citation, a parenthesis, a note mark
# (「と呼ぶ[1]」「という説である（同等説）[2]」「できた1）」). The predicate before it
# decides whether the sentence ends in a noun.
TAIL_NOTE_RE = re.compile(
    r"(?:\s*(?:\[[\d,\s\-–〜~]+\]|［[^［］]*］|（[^（）]*）|\([^()]*\)|(?<=[ぁ-ゖ])\d+）))+\s*$"
)


def _pos(m) -> tuple:
    return m.part_of_speech()


def _compound_particle(ms: list, i: int) -> bool:
    v = i - 1 if ms[i].surface() == "て" else i
    return (
        v >= 1 and (ms[v - 1].surface(), ms[v].dictionary_form()) in COMPOUND_PARTICLES
    )


def _token_hits(ms: list, i: int, academic: bool) -> list[tuple[str, str]]:
    """Return the (check, excerpt) pairs the token ms[i] gives, in the order of the checks."""
    hits: list[tuple[str, str]] = []
    m = ms[i]
    pos = _pos(m)
    surf = m.surface()
    lemma = m.dictionary_form()

    # が as a 接続助詞 joins two clauses; the guideline keeps it for
    # contrast. Whether the clauses contrast is the caller's reading.
    if pos[0] == "助詞" and pos[1] == "接続助詞" and surf == "が":
        hits.append(
            (
                "ga_conjunction",
                "".join(x.surface() for x in ms[max(0, i - 6) : i + 1]),
            )
        )

    # させていただく: する(未然)+せる+て+いただく, in any spelling of いただく.
    if (
        lemma == "せる"
        and i >= 1
        and ms[i - 1].dictionary_form() == "する"
        and i + 2 < len(ms)
        and ms[i + 1].surface() == "て"
        and ms[i + 2].dictionary_form() in {"いただく", "頂く"}
    ):
        hits.append(
            (
                "sasete_itadaku",
                "".join(x.surface() for x in ms[max(0, i - 2) : i + 3]),
            )
        )

    # passive: れる/られる right after a verb (possible, honorific and
    # spontaneous readings share the form, so the ruling is the caller's).
    if (
        pos[0] == "助動詞"
        and lemma in {"れる", "られる"}
        and i > 0
        and _pos(ms[i - 1])[0] == "動詞"
    ):
        hits.append(("passive", ms[i - 1].surface() + surf))

    # 漢字１字＋する, either as one verb token (資する) or as a one-kanji
    # noun followed by する (達＋する).
    if (
        pos[0] == "動詞"
        and KANJI_SURU_RE.match(lemma)
        and lemma not in KANJI_SURU_ALLOW
    ):
        hits.append(("kanji_suru", surf))
    elif (
        pos[0] == "名詞"
        and len(surf) == 1
        and re.match(r"[一-鿿]", surf)
        and i + 1 < len(ms)
        and ms[i + 1].dictionary_form() == "する"
        and _pos(ms[i + 1])[0] == "動詞"
        and surf + "する" not in KANJI_SURU_ALLOW
    ):
        hits.append(("kanji_suru", surf + ms[i + 1].surface()))

    if surf in {"等", "など"} and pos[0] in {"助詞", "接尾辞", "名詞"}:
        hits.append(("etc", surf))

    if academic:
        context = "".join(x.surface() for x in ms[max(0, i - 4) : i + 2])
        if pos[0] == "助詞" and surf == "って":
            hits.append(("tte", context))
        if pos[0] == "助動詞" and lemma == "た" and surf in {"たら", "だら"}:
            hits.append(("tara", context))
    return hits


def _joint_at(ms: list, i: int) -> tuple[bool, bool]:
    """Return (joint, before_comma) for the token ms[i]."""
    pos = _pos(ms[i])
    before_comma = i + 1 < len(ms) and _pos(ms[i + 1])[1] == "読点"
    is_joint = (pos[0] == "助詞" and pos[1] == "接続助詞") or (
        pos[0] in {"動詞", "形容詞", "助動詞"}
        and pos[5].startswith("連用形")
        and before_comma
    )
    return is_joint and not _compound_particle(ms, i), before_comma


def _predicate_body(ms: list, body: list) -> list:
    """Return `body` without the citation or parenthesis that follows the predicate."""
    text = "".join(m.surface() for m in ms)
    core = TAIL_NOTE_RE.sub("", text)
    if core != text and core.strip():
        from sudachipy import SplitMode

        return (
            strip_trailing_symbols(list(get_tokenizer().tokenize(core, SplitMode.C)))
            or body
        )
    return body


def _ends_in_noun(body: list) -> bool:
    """True when the last content morpheme is a noun."""
    last = body[-1]
    has_letters = re.search(
        r"[一-鿿々ぁ-ゖァ-ヺA-Za-z0-9]", last.surface()
    )  # emoji tag as 名詞
    return _pos(last)[0] in {"名詞", "代名詞"} and bool(has_letters)


def _negated_tail(body: list) -> bool:
    """True when a negator closes the final predicate chunk."""
    tail_start = 0
    for i, m in enumerate(body):
        pos = _pos(m)
        if pos[0] in {"名詞", "代名詞"} or (
            pos[0] == "助詞" and pos[1] in {"格助詞", "係助詞", "副助詞"}
        ):
            tail_start = i + 1
    # The negator has to close the predicate: only auxiliaries and particles may
    # follow it (ないだろう, ませんでした). なんとなく tokenises as なん+と+なく,
    # and that なく sits before a verb, so it stays silent.
    tail = body[tail_start:]
    for i, m in enumerate(tail):
        is_neg = (_pos(m)[0] == "助動詞" and m.dictionary_form() in NEGATORS) or (
            _pos(m)[0] == "形容詞" and m.dictionary_form() == "ない"
        )
        if is_neg and all(
            _pos(x)[0] in {"助動詞", "助詞", "補助記号"} for x in tail[i + 1 :]
        ):
            return True
    return False


def _findings_for(sentence, line: int, raw: str, ms: list) -> list[dict]:
    out: list[dict] = []

    def add(check: str, excerpt: str, **fmt) -> None:
        out.append(finding(line, check, excerpt, **fmt))

    body = strip_trailing_symbols(ms)
    if not body:
        return out

    chain = 0
    commas = 0
    for i, _ in enumerate(ms):
        for check, excerpt in _token_hits(ms, i, sentence["academic"]):
            add(check, excerpt)
        # clause chain: a 接続助詞, or a 連用形 verb/adjective before a 読点 (中止法).
        # comma chain: the same joints, counted only where a 読点 follows
        # (「、」「，」「,」). A clause closed by a noun (ため、 ところ、) is outside
        # both counts.
        joint, before_comma = _joint_at(ms, i)
        if joint:
            chain += 1
            commas += before_comma

    if chain >= CHAIN_THRESHOLD:
        add("clause_chain", raw, n=chain)
    if commas >= COMMA_CHAIN_THRESHOLD:
        add("comma_chain", raw, n=commas)

    # nominal ending: the last content morpheme is a noun and the sentence is
    # closed (a 。, or the last line of its paragraph). A hard-wrapped line that
    # ends mid-sentence has neither and is skipped. A citation or a parenthesis
    # after the predicate is set aside first.
    body = _predicate_body(ms, body)
    if _ends_in_noun(body) and sentence["closed"]:
        add("nominal_ending", raw)

    # negated predicate: a negator inside the final predicate chunk, i.e. after
    # the last noun or case/topic particle.
    if _negated_tail(body):
        add("negated_predicate", raw)
    return out


def run(text: str, academic: bool = False) -> tuple[list[dict], dict]:
    # A deck extract holds its slide text in `- ` items, which the mask blanks; read
    # them as body text, and leave the 体言止め of a bullet, the medium's form, alone.
    deck = any(SLIDE_RE.match(x) for x in text.split("\n"))
    items = {
        no for no, x in enumerate(text.split("\n"), 1) if deck and x.startswith("- ")
    }
    body_text = re.sub(r"^- ", "", text, flags=re.MULTILINE) if deck else text
    masked = mask_markdown_structure(body_text)
    lines = iter_lines_with_no(masked)
    raw_by_no = dict(iter_lines_with_no(body_text))
    sentences = split_sentences_with_lines(lines, raw_by_no)
    tok = get_tokenizer()
    from sudachipy import SplitMode

    findings: list[dict] = []
    for no, sent, raw in sentences:
        # The splitter drops the 。 it split on, so look at what follows the
        # piece in its source line: a delimiter, or nothing at a paragraph end.
        raw_line = raw_by_no.get(no, "")
        idx = raw_line.find(raw)
        after = raw_line[idx + len(raw) :].lstrip() if idx >= 0 else ""
        next_line = raw_by_no.get(no + 1, "")
        closed = after.startswith(("。", "！", "？", "．")) or (
            after == "" and not next_line.strip()
        )
        ms = list(tok.tokenize(sent, SplitMode.C))
        findings.extend(
            f
            for f in _findings_for(
                {"closed": closed, "academic": academic}, no, raw, ms
            )
            if not (f["check"] == "nominal_ending" and no in items)
        )
    findings = sorted(findings + structure_findings(text, tok), key=lambda f: f["line"])
    counts: dict[str, int] = {}
    for f in findings:
        counts[f["check"]] = counts.get(f["check"], 0) + 1
    stats = {"sentences": len(sentences), "by_check": counts}
    return findings, stats


def main() -> int:
    if sys.argv[1:] == ["--nj-dir"]:
        print(TEXTCORE_DIR)
        return 0
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file")
    ap.add_argument(
        "--academic",
        action="store_true",
        help="also list the spoken particles tte and tara",
    )
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    text, err = read_source_file(Path(args.file))
    if err:
        print(err, file=sys.stderr)
        return 1
    findings, stats = run(text, academic=args.academic)
    if args.json:
        print(
            json.dumps(
                {"file": args.file, "stats": stats, "findings": findings},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    for f in findings:
        print(f"L{f['line']} [{f['check']}] {f['excerpt']} - {f['hint']}")
    print(
        f"{len(findings)} finding(s) in {stats['sentences']} sentence(s): {stats['by_check']}"
    )
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(
        encoding="utf-8"
    )  # a cp932 or cp1252 console cannot print Japanese
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
