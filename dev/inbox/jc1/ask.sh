#!/usr/bin/env bash
# Put one role prompt to one model, in a scratch directory, and store the raw answer.
#
# usage: dev/inbox/jc1/ask.sh MODEL PROMPT_FILE OUT_FILE
#   MODEL: gpt (gpt-6.3-astra, effort high, read-only) | gemini (gemini-4-neon-xhigh)
#          | claude (claude-opus-5-5, effort xhigh)
# The lineup is the maintainer's of 2026-12-15. The model runs in an empty temporary directory, so the
# repository is not in its reach and the prompt has to carry its own context (docs/decisions/001).
# `codex` and `agy` do not start inside the Claude Code sandbox; run this outside it for gpt and gemini.
# CODEX_HOME is taken from the environment. Adapted from dev/inbox/si7/ask.sh.
set -eu
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
MODEL="$1"; PROMPT="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
OUT="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
SCRATCH="$(mktemp -d)"
cd "$SCRATCH"
case "$MODEL" in
  gpt)
    codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -s read-only --skip-git-repo-check \
      -C "$SCRATCH" -o "$OUT" "$(cat "$PROMPT")" < /dev/null > "$SCRATCH/codex.log" 2>&1
    ;;
  gemini)
    agy -p "$(cat "$PROMPT")" --model gemini-4-neon-xhigh --print-timeout 25m > "$OUT" 2> "$SCRATCH/agy.log"
    ;;
  claude)
    claude -p "$(cat "$PROMPT")" --model claude-opus-5-5 --effort xhigh > "$OUT" 2> "$SCRATCH/claude.log"
    ;;
  *) echo "unknown model $MODEL" >&2; exit 2 ;;
esac
echo "wrote ${OUT#"$ROOT"/} ($(wc -c < "$OUT" | tr -d ' ') bytes) from $MODEL"
