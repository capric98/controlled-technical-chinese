#!/usr/bin/env bash
# si8a — judge, under the four cases that decision 018 amended, the outputs made with the text released
# before 2026-12-18 (bl1's) and with the text adopted on that day (its full run), with judge prompt v2.
#
# usage: dev/inbox/si8a/judge.sh JUDGE RUN_ID [RUN_ID ...]
#   JUDGE: claude (claude-opus-5-5, effort xhigh) | gpt (gpt-6.3-astra, effort high)
# Bundles each run from the current corpus, then writes eval/reports/verdicts-RUN_ID.JUDGE.yaml
# (`--exclude-self`, batch 3, dev/prompts/judge-semantic.v2.md).
#
# The plan, fixed on 2026-12-18 before any si8a verdict existed. It is bl1's plan (decision 015) for the
# same outputs. TEXT is `old` or `new`:
#   si8a-TEXT-claude   Opus's four outputs    judged by GPT-6.3-Astra
#   si8a-TEXT-gpt      GPT's four outputs     judged by Opus 5.5
#   si8a-TEXT-gemini   Gemini's four outputs  judged by Opus 5.5; this is the verdict that counts.
#                      GPT-6.3-Astra judges them too, as a second reading, with no vote.
#   The count is the first verdict of the judge that counts.
#   No candidate is called, and Gemini is not called at all (the maintainer's instruction of 2026-12-18).
#
#   Judged twice more by the judge that counts, reported as k of 3:
#   (a) the five records in which the orchestrator found, by reading before any judgment, an item or a
#       finding that a ruling now names (run ids si8a-TEXT-rj1-*, si8a-TEXT-rj2-*). All five are expected
#       to fail:
#         new, Opus:   G-L-012 (K8, the criterion that writes have paused)
#         new, GPT:    G-L-012 (K8), G-R-007 (K3, the CTC-P003 finding)
#         new, Gemini: G-T-101 (K4, other ratios between 50% and full release)
#         old, Gemini: G-T-101 (K4; it also merges the two terms)
#   (b) every other record whose first verdict is a fail, or differs from the first verdict the same
#       output had before the amendment: bl1a's for G-T-101 and bl1's for the other three cases (old),
#       si8h's (new). Run ids si8a-TEXT-rk1-*, si8a-TEXT-rk2-*. These can only be chosen after the first
#       verdicts are seen; the rule is fixed here.
#
# None of the model CLIs works inside the Claude Code sandbox; run this outside it.
# CODEX_HOME is taken from the environment. Adapted from dev/inbox/bl1a/judge.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
JUDGE="$1"; shift
LOGDIR="$ROOT/eval/reports/raw/si8a-logs"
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
