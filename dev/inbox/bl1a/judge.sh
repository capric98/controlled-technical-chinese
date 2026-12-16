#!/usr/bin/env bash
# bl1a — judge bl1's outputs on the ten cases that decision 016 amended, with judge prompt v2.
#
# usage: dev/inbox/bl1a/judge.sh JUDGE RUN_ID [RUN_ID ...]
#   JUDGE: claude (claude-opus-5-5, effort xhigh) | gpt (gpt-6.3-astra, effort high)
# Bundles each run from the current corpus, then writes eval/reports/verdicts-RUN_ID.JUDGE.yaml
# (`--exclude-self`, batch 3, dev/prompts/judge-semantic.v2.md).
#
# The plan, fixed on 2026-12-16 before any bl1a verdict existed. It is bl1's plan (decision 015,
# dev/inbox/bl1/judge.sh) for the same outputs:
#   bl1a-claude   Opus's ten outputs    judged by GPT-6.3-Astra
#   bl1a-gpt      GPT's ten outputs     judged by Opus 5.5
#   bl1a-gemini   Gemini's ten outputs  judged by Opus 5.5; this is the verdict that counts.
#                 GPT-6.3-Astra judges them too, as a second reading, with no vote.
#   The count is the first verdict of the judge that counts, as in bl1.
#
#   Judged twice more by the judge that counts (run ids bl1a-rj1-*, bl1a-rj2-*), reported as k of 3:
#   (a) the seven records that decision 016 names, whatever their first verdict. They are started
#       together with the first judgments.
#         Opus's:   G-S-003, G-P-001, G-L-013 (expected to pass), G-P-004, G-T-103 (expected to fail)
#         Gemini's: G-A-005 (expected to pass), G-A-003 (expected to fail)
#   (b) every other record whose first verdict is a fail, or differs from its first verdict in bl1.
#       These can only be chosen after the first verdicts are seen; the rule is fixed here.
#       (Added after the first verdicts, a naming detail only: these go to run ids bl1a-rk1-*,
#       bl1a-rk2-*, so that the verdict files of (a) stay as they were written. The records were
#       GPT's G-A-003 and G-T-101 and Gemini's G-T-101: a fail each, as in bl1. No first verdict
#       of a judge that counts differs from bl1's outside the seven of (a). Three verdicts of the
#       second reading differ; the second reading is judged once, as planned.)
#
# What differs from bl1 besides the ten cases: a batch holds three of these ten records, where in
# bl1 a record shared its batch with other cases of its gold family.
#
# None of the model CLIs works inside the Claude Code sandbox; run this outside it.
# CODEX_HOME is taken from the environment. Adapted from dev/inbox/bl1/judge.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
JUDGE="$1"; shift
LOGDIR="$ROOT/eval/reports/raw/bl1a-logs"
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
  grep -E "^wrote eval/reports/verdicts|^  fail|ERROR judging|WARNING|NOTE" "$LOGDIR/judge-$run-$JUDGE.log"
done
