"""lint_state.py - the per-session files lint.py's hooks keep: block counters, reply files and the reply log."""

from __future__ import annotations

import contextlib
import hashlib
import os
import re
import time
from pathlib import Path

MAX_BLOCKS = 3
STALE = 86400  # seconds after which a block counter or a reply file is left over from an ended session


def session_id(data: dict) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "", str(data.get("session_id") or "")) or "nosid"


def state_dir():
    """Return $CLAUDE_PLUGIN_DATA, which Claude Code gives every hook, after removing stale files."""
    if not os.environ.get("CLAUDE_PLUGIN_DATA"):
        return None
    base = Path(os.environ["CLAUDE_PLUGIN_DATA"])
    base.mkdir(parents=True, exist_ok=True)
    now = time.time()
    for f in [*base.glob("block-*"), *base.glob("gate-*"), *base.glob("reply-*.txt")]:
        with contextlib.suppress(OSError):
            if now - f.stat().st_mtime > STALE:
                f.unlink()
    return base


def repeats_blocks(counter: Path, blocking: list[dict], hits: list[dict]) -> bool:
    """Count a block on these findings in `counter`; True once it passes MAX_BLOCKS in a row."""
    # The loop guard counts blocks on the same findings: a new finding is reported afresh.
    found = sorted(f"{m.get('ruleId')}|{m.get('message')}" for m in blocking) + sorted(
        f"{h['matched']}|{h['instead']}" for h in hits
    )
    sig = hashlib.sha256("\n".join(found).encode("utf-8")).hexdigest()[:16]
    try:
        count, last = counter.read_text(encoding="utf-8").split()
        count = int(count) + 1 if last == sig else 1
    except (OSError, ValueError):
        count = 1
    counter.write_text(f"{count} {sig}", encoding="utf-8")
    return count > MAX_BLOCKS


def log_reply(
    data: dict,
    blocking: list[dict],
    hits: list[dict],
    advisory: list[dict],
    home: Path,
) -> None:
    """Append one line per finding: time|L<line>|<rule or register>|<message or word>|<advisory or instead>."""
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    first = lambda m: (str(m.get("message") or "").splitlines() or [""])[0]
    lines = (
        [f"{stamp}|L{m.get('line')}|{m.get('ruleId')}|{first(m)}|" for m in blocking]
        + [f"{stamp}|L{h['line']}|register|{h['matched']}|{h['instead']}" for h in hits]
        + [
            f"{stamp}|L{m.get('line')}|{m.get('ruleId')}|{first(m)}|advisory"
            for m in advisory
        ]
    )
    base = Path(os.environ.get("PROSE_LINT_REPLY_LOG_DIR") or home / "logs" / "replies")
    # the log serves a later review; the findings still reach the next prompt
    with contextlib.suppress(OSError):
        base.mkdir(parents=True, exist_ok=True)
        with (base / f"{session_id(data)}.log").open("a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
