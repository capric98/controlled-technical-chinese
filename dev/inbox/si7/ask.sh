#!/usr/bin/env bash
# Put one role prompt to one model, in a scratch directory, and store the raw answer.
#
# usage: dev/inbox/si7/ask.sh MODEL PROMPT_FILE OUT_FILE
#   MODEL: gpt (gpt-6.2-sol, effort xhigh, read-only) | gemini (gemini-4-neon-high) | claude (claude-opus-5-5)
# The model runs in an empty temporary directory, so the repository is not in its reach and the prompt has
# to carry its own context (docs/decisions/001: independence before discussion).
# `codex` and `agy` do not start inside the Claude Code sandbox; run this outside it for gpt and gemini.
# CODEX_HOME is taken from the environment.
set -eu
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
MODEL="$1"; PROMPT="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
OUT="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
SCRATCH="$(mktemp -d)"
cd "$SCRATCH"
case "$MODEL" in
  gpt)
    codex exec -m gpt-6.2-sol -c model_reasoning_effort=xhigh -s read-only --skip-git-repo-check \
      -C "$SCRATCH" -o "$OUT" "$(cat "$PROMPT")" < /dev/null > "$SCRATCH/codex.log" 2>&1
    ;;
  gemini)
    agy -p "$(cat "$PROMPT")" --model gemini-4-neon-high --print-timeout 25m > "$OUT" 2> "$SCRATCH/agy.log"
    ;;
  claude)
    claude -p "$(cat "$PROMPT")" --model claude-opus-5-5 > "$OUT" 2> "$SCRATCH/claude.log"
    ;;
  *) echo "unknown model $MODEL" >&2; exit 2 ;;
esac
echo "wrote ${OUT#"$ROOT"/} ($(wc -c < "$OUT" | tr -d ' ') bytes) from $MODEL"
