#!/usr/bin/env bash
# session-start.sh - run setup.py once per plugin version, in the background.
#
# The SessionStart hook calls this on every session. It returns at once when
# $PROSE_LINT_HOME/.setup-version names this plugin's version. Otherwise it
# fetches uv into $PROSE_LINT_HOME/bin when uv is not on PATH (uv then fetches
# Python), runs setup.py, and prints one line for Claude with the log's path.

# An async hook reaches Claude through JSON additionalContext alone, so a hook
# run reruns this script and hands its lines over as one JSON object.
if [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -z "${PROSE_LINT_SESSION_START:-}" ]; then
  out=$(PROSE_LINT_SESSION_START=1 bash "$0")
  [ -z "$out" ] && exit 0
  out=${out//\\/\\\\}
  out=${out//\"/\\\"}
  out=${out//$'\t'/\\t}
  out=${out//$'\r'/}
  out=${out//$'\n'/\\n}
  printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$out"
  exit 0
fi

H="${PROSE_LINT_HOME:-$HOME/.prose-lint}"
# Git Bash: C:/x would split PATH at its colon.
command -v cygpath >/dev/null 2>&1 && H=$(cygpath -u "$H")
ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
want=$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' "$ROOT/.claude-plugin/plugin.json" | head -n 1)
# An update shows no install dialog, so a user who updated has never been asked.
# CLAUDE_PLUGIN_ROOT tells a hook run from the skill's Bash call, which gets no option values;
# .hooks-notice keeps the notice to one per version, apart from when setup ran.
if [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -z "${CLAUDE_PLUGIN_OPTION_LINT_HOOKS+x}" ] &&
  [ "$(cat "$H/.hooks-notice" 2>/dev/null)" != "$want" ]; then
  echo "prose-lint: the wording-check hooks are on; tell the user that /plugin configure prose-lint@prose-lint turns them off"
  mkdir -p "$H" && echo "$want" >"$H/.hooks-notice"
fi
[ "$(cat "$H/.setup-version" 2>/dev/null)" = "$want" ] && exit 0

mkdir -p "$H/bin"
# Two sessions starting together would run npm install into one directory.
lock="$H/.setup-lock"
[ -n "$(find "$lock" -maxdepth 0 -mmin +30 2>/dev/null)" ] && rmdir "$lock"
if ! mkdir "$lock" 2>/dev/null; then
  echo "prose-lint: setup is already running in another session; its log is $H/setup.log"
  exit 0
fi
trap 'rmdir "$lock"' EXIT
log="$H/setup.log"
export PATH="$PATH:$H/bin"

UV=0.13.10
if ! command -v uv >/dev/null 2>&1; then
  case "$(uname -m)" in arm64 | aarch64) arch=aarch64 ;; *) arch=x86_64 ;; esac
  case "$(uname -s)" in
    Darwin) asset="uv-$arch-apple-darwin.tar.gz" ;;
    Linux) asset="uv-$arch-unknown-linux-gnu.tar.gz" ;;
    *) asset="uv-$arch-pc-windows-msvc.zip" ;;
  esac
  # SHA-256 from the .sha256 file beside each asset of the uv release.
  case "$asset" in
    uv-x86_64-pc-windows-msvc.zip) sum=297b3881fe1adfb922becc2c1613202abb41dc83ea5ff43d472aa087ca1f8683 ;;
    uv-aarch64-pc-windows-msvc.zip) sum=f223bcd3fa010174ffeeb885cc1d5334bb81388640c65baa5b8b42b47017337e ;;
    uv-x86_64-unknown-linux-gnu.tar.gz) sum=bf65ac1a0af10f92c522d91ac096c7c0a39657647b155577e7836c2cbbb4526c ;;
    uv-aarch64-unknown-linux-gnu.tar.gz) sum=14590f644805a6234ffe071154340669e38137f38e60aa9629690119704107d2 ;;
    uv-x86_64-apple-darwin.tar.gz) sum=153e03197588204c04fc4c81cc4bafbfa4280222a385e4ee36a87aeec0ae63b4 ;;
    uv-aarch64-apple-darwin.tar.gz) sum=e419bf07533bdbf48795fc793601c834dd79db57a8c49ce8e25cfe3a8639958d ;;
  esac
  tmp=$(mktemp -d)
  if curl -fsSL -o "$tmp/$asset" "https://github.com/astral-sh/uv/releases/download/$UV/$asset" &&
    [ "$( (sha256sum "$tmp/$asset" 2>/dev/null || shasum -a 256 "$tmp/$asset") | cut -d ' ' -f 1)" = "$sum" ]; then
    case "$asset" in
      *.zip) unzip -qo "$tmp/$asset" -d "$H/bin" ;;
      *) tar xzf "$tmp/$asset" -C "$H/bin" --strip-components 1 ;;
    esac
  fi
  rm -rf "$tmp"
fi
if ! command -v uv >/dev/null 2>&1; then
  echo "prose-lint: setup could not fetch uv; install uv, then run: uv run python \"$ROOT/skills/prose-lint/scripts/setup.py\""
  exit 0
fi

# --no-project keeps uv away from a pyproject.toml in the session's directory.
uv run --no-project python "$ROOT/skills/prose-lint/scripts/setup.py" >"$log" 2>&1
if [ "$(cat "$H/.setup-version" 2>/dev/null)" = "$want" ]; then
  echo "prose-lint: linters set up in $H (log: $log)"
else
  echo "prose-lint: setup left a layer unready; its skip and fail lines are in $log:"
  grep -E '^(skip|fail):' "$log"
fi
