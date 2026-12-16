#!/usr/bin/env bash
# bl1 — judge several run directories side by side with one judge and judge prompt v2, and wait for all.
#
# usage: dev/inbox/bl1/judge.sh JUDGE RUN_ID [RUN_ID ...]
#   JUDGE: claude (claude-opus-5-5, effort xhigh) | gpt (gpt-6.3-astra, effort high)
# Bundles each run, then writes eval/reports/verdicts-RUN_ID.JUDGE.yaml (`--exclude-self`, batch 3,
# dev/prompts/judge-semantic.v2.md).
#
# Who judges what, fixed before the first output existed (2026-12-16):
#   Opus's outputs    GPT-6.3-Astra
#   GPT's outputs     Opus 5.5
#   Gemini's outputs  Opus 5.5, as in si7; this is the verdict that counts.
#                     GPT-6.3-Astra judges them too, as a second reading: where the two differ the
#                     record is read by hand and reported, and the count is not changed by a vote.
#   A record whose only fail reason is `spurious_pending_item` is judged twice more by the same judge
#   (run ids bl1-rj1-*, bl1-rj2-*). The headline count is the first verdict; the summary gives k of 3.
#   Decision 015 names why: that call changed between two runs of one judge.
#
# None of the model CLIs works inside the Claude Code sandbox; run this outside it.
# CODEX_HOME is taken from the environment. Adapted from dev/inbox/jc1/judge.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
JUDGE="$1"; shift
LOGDIR="$ROOT/eval/reports/raw/bl1-logs"
mkdir -p "$LOGDIR"
export CTC_CLAUDE_MODEL=claude-opus-5-5 CTC_CLAUDE_EFFORT=xhigh
export CTC_GPT_MODEL=gpt-6.3-astra CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-xhigh
cd "$ROOT"
pids=()
for run in "$@"; do
  # two judges may read one bundle; it is rebuilt only when it is missing
  if [ ! -f "eval/reports/bundle-$run.json" ]; then
    uv run tools/ctc_eval.py bundle --run-id "$run" > "$LOGDIR/bundle-$run.log" 2>&1
  fi
done
for run in "$@"; do
  uv run tools/ctc_eval.py judge --run-id "$run" --judge "$JUDGE" --exclude-self --batch 3 \
    > "$LOGDIR/judge-$run-$JUDGE.log" 2>&1 &
  pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "judged by $JUDGE: $* (any non-zero exit: $fail)"
for run in "$@"; do
  echo "--- $run"
  grep -E "^wrote eval/reports/verdicts|^  fail|ERROR judging|WARNING" "$LOGDIR/judge-$run-$JUDGE.log"
done
