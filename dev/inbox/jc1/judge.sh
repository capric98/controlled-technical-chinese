#!/usr/bin/env bash
# Judge several jc1 runs side by side with one judge and one judge-prompt version, and wait for all.
#
# usage: dev/inbox/jc1/judge.sh JUDGE PROMPT RUN_ID [RUN_ID ...]
#   JUDGE:  claude (claude-opus-5-5, effort xhigh) | gpt (gpt-6.3-astra, effort high)
#           | gemini (gemini-4-neon-xhigh) — the maintainer's lineup of 2026-12-15
#   PROMPT: v1 | v2 (dev/prompts/judge-semantic.<PROMPT>.md)
# Writes eval/reports/verdicts-RUN_ID.JUDGE.yaml for v2 and verdicts-RUN_ID.JUDGE.v1.yaml for v1,
# for the records of the other models (`--exclude-self`), batch 3.
# The bundles must exist already: build them first, once, with `tools/ctc_eval.py bundle`, so that two
# judges never rebuild one bundle file at the same time.
# `codex` and `agy` do not start inside the Claude Code sandbox, and `claude -p` cannot see its login
# there; run this outside it. CODEX_HOME is taken from the environment.
# Run it with the harness's run_in_background. Adapted from dev/inbox/si7/judge_runs.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
JUDGE="$1"; PROMPT="$2"; shift 2
LOGDIR="$ROOT/eval/reports/raw/jc1-logs"
mkdir -p "$LOGDIR"
export CTC_CLAUDE_MODEL=claude-opus-5-5 CTC_CLAUDE_EFFORT=xhigh
export CTC_GPT_MODEL=gpt-6.3-astra CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-xhigh
cd "$ROOT"
pids=()
for run in "$@"; do
  uv run tools/ctc_eval.py judge --run-id "$run" --judge "$JUDGE" --exclude-self --batch 3 \
    --prompt "$PROMPT" > "$LOGDIR/judge-$run-$JUDGE-$PROMPT.log" 2>&1 &
  pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "judged by $JUDGE with $PROMPT: $* (any non-zero exit: $fail)"
for run in "$@"; do
  echo "--- $run"
  grep -E "^wrote eval/reports/verdicts|^  fail|ERROR judging|WARNING" "$LOGDIR/judge-$run-$JUDGE-$PROMPT.log"
done
