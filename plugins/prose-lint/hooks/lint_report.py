"""lint_report.py - the tiers and the message text of lint.py's hooks.

lint.py imports this module from its own folder: it holds the rule tiers, the
plan markers and the functions that turn findings into the lines Claude reads.
"""

from __future__ import annotations

import re

MAX_SHOWN = 20
# Points a plan has not settled, which Claude settles by investigating.
OPEN_MARKS = (
    r"\bTBD\b",
    r"\bTBC\b",
    r"\bTODO\b",
    r"\?\?\?",
    r"open questions?",
    r"to be (decided|determined|confirmed)",
    r"decide later",
    r"we (need to|should) decide",
    r"which approach",
    r"\bunclear\b",
    r"not sure",
    "未定",
    "検討中",
    "後で決める",
    "どちらか",
    "いずれか",
)
# Points only the user can settle, through AskUserQuestion.
CONFIRM_MARKS = (
    r"needs? confirmation",
    r"\bunconfirmed\b",
    r"confirm with the user",
    r"ask the user",
    r"if the user (prefers|wants)",
    r"user decides",
    r"\bpending\b",
    "要確認",
    "未確認",
    "不明",
    "ユーザーに確認",
)
OPEN = re.compile("|".join(OPEN_MARKS), re.IGNORECASE)
CONFIRM = re.compile("|".join(CONFIRM_MARKS), re.IGNORECASE)

# The last segment of a textlint rule id, so preset prefixes do not matter.
JA_BLOCKING = {
    "ja-no-redundant-expression",
    "ja-no-abusage",
    "ja-no-successive-word",
    "no-doubled-conjunctive-particle-ga",
    "no-double-negative-ja",
    "no-dropping-the-ra",
    "no-dropping-i",
    "no-insert-dropping-sa",
    "no-filler",
    "no-mix-dearu-desumasu",
    "prefer-tari-tari",
    "ja-keishikimeishi",
    "ja-hiragana-hojodoushi",
    "ja-hiragana-daimeishi",
    "ja-hiragana-fukushi",
    "prh",
}
JA_ADVISORY = {
    "no-doubled-joshi",
    "no-doubled-conjunction",
    "sentence-length",
    "max-ten",
    "no-ai-hype-expressions",
    "ai-tech-writing-guideline",
    "no-ai-words",
    "no-synonyms",
    "ja-no-weak-phrase",
}


def textlint_lines(messages: list[dict], suffix: str = "") -> list[str]:
    out = [
        f"L{m.get('line')} [{m.get('ruleId')}] {(str(m.get('message') or '').splitlines() or [''])[0]}{suffix}"
        for m in messages[:MAX_SHOWN]
    ]
    if len(messages) > MAX_SHOWN:
        out.append(f"... and {len(messages) - MAX_SHOWN} more.")
    return out


def hit_lines(hits: list[dict]) -> list[str]:
    """One line per register row: the lines it matched, the words, the replacement."""
    rows: dict[tuple, list[dict]] = {}
    for h in hits:
        rows.setdefault((h["instead"], h["why"]), []).append(h)
    out = []
    for (instead, why), group in list(rows.items())[:MAX_SHOWN]:
        at = ", ".join(dict.fromkeys(f"L{h['line']}" for h in group))
        words = ", ".join(dict.fromkeys(f'"{h["matched"]}"' for h in group))
        out.append(f"{at} {words} -> {instead}" + (f" ({why})" if why else ""))
    if len(rows) > MAX_SHOWN:
        out.append(f"... and {len(rows) - MAX_SHOWN} more rows.")
    return out


def markers(text: str, pattern) -> list[str]:
    """Return 'L<n> <line>' for each line outside code fences that the pattern matches."""
    out, fence = [], False
    for no, line in enumerate(text.splitlines(), 1):
        if re.match(r"\s*```", line):
            fence = not fence
        elif not fence and pattern.search(line):
            out.append(f"L{no} {line.strip()}")
    return out


def finding_notes(
    blocking: list[dict], hits: list[dict], advisory: list[dict], notation: int
) -> list[str]:
    """Return the lines that report textlint, register and advisory findings of a file."""
    out = []
    if blocking:
        out.append(
            f"textlint reported {len(blocking)} finding(s) to fix. Rewrite those passages before continuing."
        )
        out += textlint_lines(blocking)
    if hits:
        out.append(
            f"The register matched {len(hits)} wording(s). A hit may stay when the wording is right "
            "in context; say why. Otherwise rewrite it."
        )
        out += hit_lines(hits)
    if advisory:
        out.append(
            f"{len(advisory)} advisory finding(s) do not block: fix the ones that hold and say why each "
            "of the others stays."
        )
        out += textlint_lines(advisory)
    if notation:
        out.append(
            f"{notation} notation finding(s) were also reported; leave them alone."
        )
    if blocking or hits or advisory:
        out.append(
            "Rewrite the sentence a finding sits in, and keep what the sentence did: how sure it is, the "
            "reason or the contrast it carried, and its tie to the sentences around it. Add no fact."
        )
    return out


def comma_findings(report) -> tuple[list[dict], list[dict]]:
    """Return touten.py's report as findings: the 読点 its table takes out, and its heavy sentences."""
    report = report or {}
    removed = [
        {
            "line": r["line"],
            "ruleId": f"touten/{r['kind']}",
            "message": f"{r['excerpt']} — {r['reason']}",
        }
        for r in report.get("removed") or []
    ]
    heavy = [
        {
            "line": h["line"],
            "ruleId": "touten/heavy",
            "message": f"{h['excerpt']}… — {h['commas']} 読点 in a sentence of {h['chars']} characters",
        }
        for h in report.get("heavy") or []
    ]
    return removed, heavy


def comma_notes(removed: list[dict], heavy: list[dict]) -> list[str]:
    """Return the lines that report the 読点 touten.py's table takes out and its heavy sentences."""
    out = []
    if removed:
        out.append(
            f"touten.py's table takes {len(removed)} 読点 out: the writers of business documents leave them "
            "out there. Delete each 読点 marked 【、】 and change no word."
        )
        out += textlint_lines(removed)
    if heavy:
        out.append(
            f"{len(heavy)} sentence(s) hold 4 読点 or more, counted with the table's 読点 out. Rewrite each: "
            "split it where it turns to a second point, or set its parallel items in a list or a table. Keep "
            "what the sentence says and add no fact. A long sentence of a 公用文 or a paper holds more; when "
            "the file is one, say so and leave it."
        )
        out += textlint_lines(heavy)
    return out


def profile_notes(flat, norm) -> list[str]:
    """Return the notes for flow.py's flat profile and norm.py's off-baseline result."""
    out = []
    if flat:
        out.append(
            f"flow.py reads this file as flat: {flat['lone_pct']} % of its body sentences join nothing around "
            f"them, and a sentence holds {flat['joints_per_sentence']} clause joints. Reread it by paragraph. Join "
            "sentences whose cause, contrast or condition the text already states, and end each sentence by "
            "what it is: a fact, its reason, a judgement, a request. Add no fact, and leave a list of steps or "
            "of measured values as it is. This does not block."
        )
    if norm:
        marked = [r for r in norm["rates"] if r["mark"]]
        out.append(
            f"norm.py reads this file as off its baseline of human-written text ({norm['baseline']}): "
            + "; ".join(
                f"{r['rate']} {r['value']}, where 95 % of the baseline documents hold "
                f"{r['low'] if r['mark'] == 'low' else r['high']} or {'more' if r['mark'] == 'low' else 'less'}"
                for r in marked
            )
            + ". The text leaves out forms ordinary Japanese uses. Reread it by paragraph and write the "
            "sentences as a news article or a business report would: "
            + " ".join(r["hint"] + "。" for r in marked)
            + " Add no fact. This does not block."
        )
    return out


def plan_notes(text: str, blocking: list[dict]) -> list[str]:
    """Return the lines that report the open points and textlint findings of a plan."""
    out = []
    open_, confirm = markers(text, OPEN), markers(text, CONFIRM)
    if open_:
        out += [
            f"{len(open_)} point(s) look unresolved. Investigate each and write the answer into the plan:",
            *open_[:MAX_SHOWN],
        ]
    if confirm:
        out += [
            (
                f"{len(confirm)} point(s) look unconfirmed. Settle them with AskUserQuestion, then write the "
                "answer into the plan:"
            ),
            *confirm[:MAX_SHOWN],
        ]
    if blocking:
        out += [
            f"textlint reported {len(blocking)} wording finding(s) in the plan. Rewrite those passages.",
            *textlint_lines(blocking),
        ]
    if open_ or confirm:
        out.append(
            "A risk or assumption stated as such under a Risks or Assumptions heading may stay; say so "
            "and present the plan again. Anything else has to be settled first."
        )
    return out


def question_text(tool_input: dict) -> str:
    """Join the questions, headers and option labels and descriptions of an AskUserQuestion call."""
    parts = []
    for q in tool_input.get("questions") or []:
        parts += [q.get("question"), q.get("header")]
        for o in q.get("options") or []:
            parts += [o.get("label"), o.get("description")]
    return "\n\n".join(str(p) for p in parts if p)


def question_notes(blocking: list[dict]) -> list[str]:
    """Return the lines that report the textlint findings of a question."""
    if not blocking:
        return []
    return [
        f"textlint reported {len(blocking)} wording finding(s) in the question. Rewrite those passages.",
        *textlint_lines(blocking),
        (
            "Line numbers count the question, its header and its option labels and descriptions, "
            "joined in that order."
        ),
    ]
