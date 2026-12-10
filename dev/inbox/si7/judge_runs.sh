#!/usr/bin/env bash
# Bundle and judge several si7 runs in parallel with one judge, never on its own outputs, and wait for all.
#
# usage: dev/inbox/si7/judge_runs.sh JUDGE RUN_ID [RUN_ID ...]
#   JUDGE: claude (claude-opus-5-5) | gpt (gpt-6.2-sol, effort high) | gemini (gemini-4-neon-high)
# Writes eval/reports/verdicts-RUN_ID.JUDGE.yaml per run, for the records of the other models
# (`--exclude-self`), batch 3, prompt dev/prompts/judge-semantic.v1.md unchanged.
# Two judges on one run each rebuild the same bundle file from the same outputs; run them one after the
# other if a candidate run is still writing into the run directory.
# `codex` and `agy` do not start inside the Claude Code sandbox; run this outside it for gpt and gemini.
# Run it with the harness's run_in_background. Adapted from dev/inbox/si6/judge_set.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
JUDGE="$1"; shift
LOGDIR="$ROOT/eval/reports/raw/si7-logs"
mkdir -p "$LOGDIR"
export CTC_CLAUDE_MODEL=claude-opus-5-5
export CTC_GPT_MODEL=gpt-6.2-sol CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-high
cd "$ROOT"
pids=()
for run in "$@"; do
  ( uv run tools/ctc_eval.py bundle --run-id "$run" \
    && uv run tools/ctc_eval.py judge --run-id "$run" --judge "$JUDGE" --exclude-self --batch 3 ) \
    > "$LOGDIR/judge-$run-$JUDGE.log" 2>&1 &
  pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "judged by $JUDGE: $* (any non-zero exit: $fail)"
for run in "$@"; do
  echo "--- $run"; grep -E "^wrote eval/reports/verdicts|^  fail|ERROR judging" "$LOGDIR/judge-$run-$JUDGE.log"
done
