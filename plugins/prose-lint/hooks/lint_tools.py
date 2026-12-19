"""lint_tools.py - lint.py's calls to the external tools that print JSON."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_json(args: list[str], stdin: str | None = None):
    try:
        out = subprocess.run(
            args,
            input=stdin,
            capture_output=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        ).stdout
        return json.loads(out) if out.strip() else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def flat_profile(path: Path):
    """Return flow.py's profile of a Japanese file when it marks the file flat, else None."""
    uv = shutil.which("uv")
    script = ROOT / "skills" / "prose-lint" / "scripts" / "flow.py"
    if not (uv and script.is_file()):
        return None
    result = run_json(
        [uv, "run", "-q", "--no-project", str(script), "--json", str(path)]
    )
    try:
        profile = result["profile"]
        return profile if profile.get("flat") else None
    except (KeyError, TypeError, AttributeError):
        return None


def touten_report(path: Path):
    """Return touten.py's report of a Japanese file, which it leaves unchanged, else None."""
    uv = shutil.which("uv")
    script = ROOT / "skills" / "prose-lint" / "scripts" / "touten.py"
    if not (uv and script.is_file()):
        return None
    result = run_json(
        [uv, "run", "-q", "--no-project", str(script), "--json", str(path)]
    )
    return result if isinstance(result, dict) else None


def off_norm(path: Path):
    """Return norm.py's result for a Japanese file when it marks the file off its baseline, else None."""
    uv = shutil.which("uv")
    script = ROOT / "skills" / "prose-lint" / "scripts" / "norm.py"
    if not (uv and script.is_file()):
        return None
    result = run_json(
        [uv, "run", "-q", "--no-project", str(script), "--json", str(path)]
    )
    try:
        return result if result.get("off") else None
    except AttributeError:
        return None
