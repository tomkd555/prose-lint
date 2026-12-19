# /// script
# requires-python = ">=3.9"
# dependencies = ["regex>=2023.0", "sudachipy>=0.6.8", "sudachidict-core>=20240409"]
# ///
"""lint.py - the plugin's wording-check hooks.

    uv run --script lint.py file|reply|inject|plan < hook-input.json

file (PostToolUse on Write and Edit) lints a Markdown, text or HTML file Claude
wrote with textlint and the register, plus vale for English, and reports the
lines the tool changed (the whole file for a new one). A source file (.py, .ps1,
.js, .ts, .json, .yml, .yaml) runs the register alone and reports the hits that
hold Japanese, which sits in its comments and strings. A textlint finding of the
blocking tier or a register hit returns decision=block; advisory and vale
findings alone go to Claude as additionalContext and leave the write in place.
A new Japanese Markdown or text file also runs scripts/flow.py and
scripts/norm.py. A file flow.py marks flat, or norm.py marks off its baseline of
human-written text, gets a note in the same way, which never blocks.
A Japanese Markdown or text file also runs scripts/touten.py, which changes
nothing here. A 読点 its table takes out of a changed line blocks, and so does a
changed sentence it lists as heavy.
A counter per file stops reporting a set of findings after it has blocked 3
times in a row. A file in a folder named claude-reply is a reply draft: the
register rows flagged chat stay out, as they do for replies.

reply (Stop) lints a Japanese reply, keeps the findings in a file under
$CLAUDE_PLUGIN_DATA and appends them to a log, one line each, in
$PROSE_LINT_REPLY_LOG_DIR (default $PROSE_LINT_HOME/logs/replies), for a tool
that grows the register from replies; inject (UserPromptSubmit) prints them, so
Claude applies them from the next reply on, and deletes the file.

plan (PreToolUse on ExitPlanMode and AskUserQuestion) denies a plan that holds
points still open or unconfirmed, or a plan or question with a textlint finding
of the blocking tier; after 2 denials in a row the call goes through.

The tiers are SKILL.md's, "Step 3a - Japanese / textlint" and "Step 3b". Every
failure exits 0: a broken lint must not stop a write or a reply.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "prose-lint" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import register
from lint_changes import patch_lines
from lint_report import (
    JA_ADVISORY,
    JA_BLOCKING,
    comma_findings,
    comma_notes,
    finding_notes,
    hit_lines,
    plan_notes,
    profile_notes,
    question_notes,
    question_text,
    textlint_lines,
)
from lint_state import MAX_BLOCKS, log_reply, repeats_blocks, session_id, state_dir
from lint_tools import flat_profile, off_norm, run_json, touten_report

HOME = Path(os.environ.get("PROSE_LINT_HOME") or Path.home() / ".prose-lint")
PROSE = {".md", ".markdown", ".txt", ".html", ".htm"}
CODE = {".py", ".ps1", ".js", ".ts", ".json", ".yml", ".yaml"}
SKIP_PARTS = {"node_modules", ".git", "__pycache__", "scratchpad"}
JAPANESE = re.compile(r"[぀-ヿ㐀-鿿]")
MAX_GATE = 2  # denials in a row before the plan gate lets a call through


def lang_of(text: str) -> str:
    """Return 'ja' when hiragana make up more than 10 % of the non-space characters."""
    body = "".join(text.split())
    hiragana = sum(1 for c in body if "぀" <= c <= "ゟ")
    return "ja" if hiragana * 10 > len(body) else "en"


def tiers(messages: list[dict], lang: str):
    """Split textlint messages into (blocking, advisory, notation count)."""
    if lang == "en":  # Step 3b: every English textlint finding is fixed when it holds
        return list(messages), [], 0
    rule = lambda m: str(m.get("ruleId", "")).rsplit("/", 1)[-1]
    blocking = [m for m in messages if rule(m) in JA_BLOCKING]
    advisory = [m for m in messages if rule(m) in JA_ADVISORY]
    return blocking, advisory, len(messages) - len(blocking) - len(advisory)


def textlint(path: Path, lang: str) -> list[dict]:
    js = HOME / "textlint" / "node_modules" / "textlint" / "bin" / "textlint.js"
    conf = (
        HOME
        / "textlint"
        / (".textlintrc.json" if lang == "ja" else ".textlintrc.en.json")
    )
    node = shutil.which("node")
    if not (node and js.is_file() and conf.is_file()):
        return []
    # textlint exits 1 when it finds anything, so the exit code says nothing here.
    result = run_json([node, str(js), "--config", str(conf), "-f", "json", str(path)])
    try:
        return [m for f in result or [] for m in f["messages"]]
    except (KeyError, TypeError):
        return []


def vale(path: Path) -> list[dict]:
    exe = shutil.which("vale")
    conf = HOME / "vale" / ".vale.ini"
    if not (exe and conf.is_file()):
        return []
    args = [exe, "--config", str(conf), "--output=JSON"]
    try:
        run = subprocess.run(
            args + [str(path)],
            capture_output=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        )
        if (
            "E201" in run.stderr
        ):  # invalid front matter stops vale, and it prints its error here
            result = run_json(
                args + ["--ext=.md"],
                register.blank_front_matter(path.read_text(encoding="utf-8")),
            )
        else:
            result = json.loads(run.stdout) if run.stdout.strip() else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return []
    try:
        return [
            {"line": a["Line"], "ruleId": a["Check"], "message": a["Message"]}
            for alerts in (result or {}).values()
            for a in alerts
        ]
    except (KeyError, TypeError, AttributeError):
        return []


def register_hits(text: str, fmt: str = "md", chat: bool = False) -> list[dict]:
    """Match the register; chat leaves out the rows flagged chat, as for a reply."""
    try:
        entries = register.load_entries(
            register.read_register(register.default_register())
        )
    except (OSError, UnicodeDecodeError):
        return []
    return register.find_hits(
        text, [e for e in entries if not (chat and "chat" in e["flags"])], fmt
    )


def prose_lang(text: str) -> str:
    """Return lang_of the running text: code fences hold no hiragana."""
    return lang_of(" ".join(t for t, _ in register.paragraphs(text)))


def textlint_text(text: str, path=None):
    """Return tiers() of textlint on text, read from path when that file holds the text."""
    lang = prose_lang(text)
    if path and Path(path).is_file():
        return tiers(textlint(Path(path), lang), lang)
    # textlint reads files, so the text goes to a temp file for the call.
    fd, tmp = tempfile.mkstemp(suffix=".md", prefix="prose-lint-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        return tiers(textlint(Path(tmp), lang), lang)
    finally:
        os.unlink(tmp)


def inside(path: Path, base: Path) -> bool:
    try:
        return path.resolve().is_relative_to(base.resolve())
    except (OSError, ValueError):
        return False


def holds_rows(path: Path) -> bool:
    """True for a register, or a file of the skill or of these hooks.

    They hold the rejected wordings as register rows and as test inputs.
    """
    parts = [p.lower() for p in path.parts]
    if any(
        parts[i : i + 2] in (["skills", "prose-lint"], ["prose-lint", "hooks"])
        for i in range(len(parts) - 1)
    ):
        return True
    return inside(path, HOME) or any(
        path.resolve() == register.default_register(kind).resolve()
        for kind in register.REGISTERS
    )


def collect_findings(path: Path, content: str, fmt: str, lines, hits: list[dict]):
    """Return (blocking, advisory, notation, hits, flat, norm, removed, heavy), cut to `lines` when given.

    removed and heavy are touten.py's findings: the 読点 its table takes out, and its heavy sentences.
    """
    if (
        path.suffix.lower() in CODE
    ):  # identifiers are ASCII: the register's Japanese hits fall in comments and strings
        hits = [h for h in hits if JAPANESE.search(h["matched"])]
        blocking, advisory, notation = [], [], 0
        flat = norm = None
        removed, heavy = [], []
    else:
        # Routed on the running text: markup, styles and code fences hold no hiragana.
        lang = (
            prose_lang(content)
            if fmt == "md"
            else lang_of(" ".join(t for t, _ in register.units(content, fmt)[0]))
        )
        blocking, advisory, notation = tiers(textlint(path, lang), lang)
        if lang == "en":
            advisory += vale(path)
        # Read once, when the file is new: an Edit changes a few lines of a document already read.
        flat = (
            flat_profile(path)
            if lang == "ja" and fmt == "md" and lines is None
            else None
        )
        norm = (
            off_norm(path) if lang == "ja" and fmt == "md" and lines is None else None
        )
        removed, heavy = comma_findings(
            touten_report(path) if lang == "ja" and fmt == "md" else None
        )
    if lines is not None:
        blocking, advisory, hits, removed, heavy = (
            [f for f in found if f.get("line") in lines]
            for found in (blocking, advisory, hits, removed, heavy)
        )
        notation = 0
    return blocking, advisory, notation, hits, flat, norm, removed, heavy


def lint_file(data: dict) -> int:
    path = Path(str((data.get("tool_input") or {}).get("file_path") or ""))
    suffix, parts = path.suffix.lower(), {p.lower() for p in path.parts}
    if suffix not in PROSE | CODE or parts & SKIP_PARTS or holds_rows(path):
        return 0
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return 0
    if not content.strip():
        return 0
    lines = patch_lines(data.get("tool_response") or {}, content)
    if lines is not None and not lines:
        return 0  # a deletion, or a rewrite with the same text, adds nothing to read

    fmt = "html" if suffix in (".html", ".htm") else "md"
    hits = register_hits(content, fmt, chat="claude-reply" in parts)
    blocking, advisory, notation, hits, flat, norm, removed, heavy = collect_findings(
        path, content, fmt, lines, hits
    )

    has_block = bool(blocking or hits or removed or heavy)
    key = hashlib.sha256(str(path).lower().encode("utf-8")).hexdigest()[:32]
    counter = (
        state_dir() or Path(tempfile.gettempdir())
    ) / f"block-{session_id(data)}-{key}"
    if not has_block:
        counter.unlink(missing_ok=True)
        if not (advisory or flat or norm):
            return 0
    elif repeats_blocks(counter, blocking + removed + heavy, hits):
        return 0

    out = [f"[prose-lint] {path}"]
    out += finding_notes(blocking, hits, advisory, notation)
    out += comma_notes(removed, heavy)
    out += profile_notes(flat, norm)
    if has_block:
        out.append(
            f"If a finding cannot be followed, state the reason and let the user decide. After "
            f"{MAX_BLOCKS} blocks in a row on the same findings, the hook stops reporting them."
        )
        result = {"decision": "block", "reason": "\n".join(out)}
    else:
        result = {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": "\n".join(out),
            }
        }
    print(json.dumps(result, ensure_ascii=False))
    return 0


def next_file(data: dict):
    # lint.sh looks for this file before it starts Python for inject.
    base = state_dir()
    return base / f"reply-{session_id(data)}.txt" if base else None


def lint_reply(data: dict) -> int:
    path = next_file(data)
    if data.get("stop_hook_active") or path is None:
        return 0
    text = str(data.get("last_assistant_message") or "")
    if not text.strip() or prose_lang(text) != "ja":
        return 0
    blocking, advisory, _ = textlint_text(text)
    hits = register_hits(text, chat=True)
    if not (blocking or advisory or hits):
        return 0
    log_reply(data, blocking, hits, advisory, HOME)
    # The Stop hook runs in the background, so a quick next prompt can come before the findings;
    # the opening words name the reply they belong to.
    head = text.strip().splitlines()[0][:30]
    total = len(blocking) + len(hits) + len(advisory)
    out = [
        f'[prose-lint] The reply that began "{head}" tripped {total} wording finding(s):'
    ]
    out += (
        textlint_lines(blocking)
        + hit_lines(hits)
        + textlint_lines(advisory, " (advisory)")
    )
    out.append(
        "Apply these from this reply on, and do not re-send that reply. A register hit may stay "
        "when the wording is right in context; say why."
    )
    # Appended: two Stop events can fire before the next prompt.
    with path.open("a", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return 0


def plan_gate(data: dict) -> int:
    tool, tool_input = data.get("tool_name"), data.get("tool_input") or {}
    if tool == "ExitPlanMode":
        text = str(tool_input.get("plan") or "")
        if not text.strip():
            return 0
        blocking = textlint_text(text, tool_input.get("planFilePath"))[0]
        out = plan_notes(text, blocking)
        head = f"[prose-lint] {tool_input.get('planFilePath') or 'the plan'}"
    elif tool == "AskUserQuestion":
        text = question_text(tool_input)
        if not text.strip():
            return 0
        out = question_notes(textlint_text(text)[0])
        head = "[prose-lint] AskUserQuestion"
    else:
        return 0

    counter = (
        state_dir() or Path(tempfile.gettempdir())
    ) / f"gate-{session_id(data)}-{tool}"
    try:
        count = int(counter.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        count = 0
    if not out or count >= MAX_GATE:
        counter.unlink(missing_ok=True)
        return 0
    counter.write_text(str(count + 1), encoding="utf-8")
    out = [
        head,
        *out,
        f"If a finding does not hold, say why and try again. After {MAX_GATE} denials the call goes through.",
    ]
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "\n".join(out),
                }
            },
            ensure_ascii=False,
        )
    )
    return 0


def inject(data: dict) -> int:
    path = next_file(data)
    if path is None:
        return 0
    try:
        text = path.read_text(encoding="utf-8")
        path.unlink()
    except OSError:
        return 0
    if text.strip():
        sys.stdout.write(text)
    return 0


def main() -> int:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        mode = {
            "file": lint_file,
            "reply": lint_reply,
            "inject": inject,
            "plan": plan_gate,
        }[sys.argv[1]]
        return mode(data) if isinstance(data, dict) else 0
    except Exception:  # noqa: BLE001 - fail open: a broken lint must not stop a write or a reply
        return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # a cp932 console cannot print Japanese
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
