"""flow_profile.py - the profile of a document's body sentences, its runs and its before/after moves for flow.py."""

from __future__ import annotations

import statistics

RUN = 3  # sentences in a row that make a run
LONG_CHARS = 100  # a sentence this long carries a ground and its claim, or a concession and a verdict
SHORT_CHARS = 30  # a sentence under this is one clause

# Below these, a document is too short to call flat, and its figures say little.
FLAT_MIN_SENTENCES = 12
FLAT_LONE_PCT = 40.0
FLAT_JOINTS = 0.6


def profile(sents: list[dict]) -> dict:
    n = len(sents)
    if not n:
        return {"sentences": 0}
    lengths = [s["chars"] for s in sents]
    mean = statistics.fmean(lengths)
    classes = {
        c: sum(1 for s in sents if s["ending"] == c)
        for c in (
            "plain",
            "explain",
            "judge",
            "stance",
            "negative",
            "question",
            "nominal",
        )
    }
    longest, run, prev = 0, 0, None
    for s in sents:
        key = (s["para"], s["form"], s["ending"])
        run = run + 1 if key == prev else 1
        prev = key
        longest = max(longest, run)
    pct = lambda k: round(100 * k / n, 1)
    return {
        "sentences": n,
        "mean_chars": round(mean, 1),
        "length_cv": round(statistics.pstdev(lengths) / mean, 2) if mean else 0.0,
        "long_pct": pct(sum(1 for x in lengths if x >= LONG_CHARS)),
        "short_pct": pct(sum(1 for x in lengths if x < SHORT_CHARS)),
        "plain_pct": pct(classes["plain"]),
        "ending_pct": {c: pct(k) for c, k in classes.items()},
        "opener_pct": pct(sum(s["opener"] for s in sents)),
        "connective_pct": pct(sum(s["connective"] for s in sents)),
        "topic_open_pct": pct(sum(s["topic"] for s in sents)),
        "paren_pct": pct(sum(s["paren"] for s in sents)),
        "joints_per_sentence": round(sum(s["joints"] for s in sents) / n, 2),
        "lone_pct": pct(sum(s["lone"] for s in sents)),
        "longest_form_run": longest,
        "flat": n >= FLAT_MIN_SENTENCES
        and pct(sum(s["lone"] for s in sents)) >= FLAT_LONE_PCT
        and sum(s["joints"] for s in sents) / n <= FLAT_JOINTS,
    }


def runs(sents: list[dict]) -> list[dict]:
    """Return the ending_run and lone_run passages."""
    out = []

    def collect(kind: str, key) -> None:
        group: list[dict] = []
        for s in sents + [None]:
            k = key(s) if s is not None else None
            if group and k is not None and k == key(group[-1]):
                group.append(s)
                continue
            if len(group) >= RUN:
                out.append(
                    {
                        "check": kind,
                        "line": group[0]["line"],
                        "to_line": group[-1]["line"],
                        "count": len(group),
                        "form": group[0]["form"] if kind == "ending_run" else "",
                        "excerpt": " / ".join(g["text"][-12:] for g in group[:4]),
                    }
                )
            group = [s] if (s is not None and k is not None) else []

    collect("ending_run", lambda s: (s["para"], s["form"], s["ending"]))
    collect("lone_run", lambda s: (s["para"],) if s["lone"] else None)
    return sorted(out, key=lambda f: (f["line"], f["check"]))


# (key, label, the direction that reads flatter: +1 when a rise is flatter, the least change that counts)
MOVES = (
    ("sentences", "sentences", +1, None),
    ("mean_chars", "mean length", -1, None),
    ("length_cv", "length variation (CV)", -1, 0.05),
    ("long_pct", "sentences of 100 characters or more %", -1, 5.0),
    ("short_pct", "sentences under 30 characters %", +1, 5.0),
    ("plain_pct", "plain endings %", +1, 5.0),
    ("opener_pct", "sentences with an opener %", -1, 5.0),
    ("joints_per_sentence", "joints per sentence", -1, 0.15),
    ("lone_pct", "lone sentences %", +1, 5.0),
    ("longest_form_run", "longest run of one ending", +1, 1),
)


def compare(before: dict, after: dict) -> list[dict]:
    rows = []
    for key, label, sign, least in MOVES:
        b, a = before.get(key, 0), after.get(key, 0)
        if key == "sentences":
            flatter = (
                b > 0 and a >= b * 1.15
            )  # sentences cut apart: over 15 % more of them
        elif key == "mean_chars":
            flatter = b > 0 and a <= b * 0.85
        else:
            flatter = (a - b) * sign >= least
        rows.append(
            {
                "key": key,
                "label": label,
                "before": b,
                "after": a,
                "flatter": bool(flatter),
            }
        )
    return rows
