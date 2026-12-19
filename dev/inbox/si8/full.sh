#!/usr/bin/env bash
# si8 — the full gold corpus on one candidate SKILL.md, and its judging.
#
# usage: dev/inbox/si8/full.sh run   MODEL SKILL_PATH LANE [LANE ...]
#        dev/inbox/si8/full.sh judge JUDGE RUN_ID [RUN_ID ...]
#   MODEL, JUDGE: claude (claude-opus-5-5, effort xhigh) | gpt (gpt-6.3-astra, effort high)
#                 | gemini (gemini-4-neon-xhigh, run only) — the maintainer's lineup of 2026-12-15
#   LANE: gold families joined by commas, run one after another inside the lane: A | L,P,S | ...
# `run` writes eval/reports/raw/si8f-MODEL-FAMILY/<case>.MODEL.json; an output that exists is kept.
# `judge` bundles each run and writes eval/reports/verdicts-RUN_ID.JUDGE.yaml (`--exclude-self`, batch 3,
# dev/prompts/judge-semantic.v2.md), as in bl1 and bl1a.
#
# The plan, fixed on 2026-12-16 before any si8f output existed. It is bl1's plan (decision 015):
#   Opus's outputs    judged by GPT-6.3-Astra
#   GPT's outputs     judged by Opus 5.5
#   Gemini's outputs  judged by Opus 5.5; this is the verdict that counts. GPT-6.3-Astra judges them
#                     too, as a second reading, with no vote.
#   The count is the first verdict of the judge that counts. What it is compared with is the baseline's
#   first verdict on the same case and model: bl1a's for the ten cases decision 016 amended, bl1's for
#   the other 46.
#   A record whose first verdict differs from the baseline's, in either direction, and every record
#   that fails, is judged twice more by the judge that counts (run ids si8f-rj1-*, si8f-rj2-*) and
#   reported as k of 3, and its output is read by hand beside the baseline's output. One run of a
#   model on a case is one draw: where the hand reading cannot say whether the candidate's text or
#   chance moved the record, the case is run again on both texts (dev/inbox/si8/run_reps.sh, KIND
#   full) and the summary gives the counts.
#
# None of the model CLIs works inside the Claude Code sandbox; run this outside it.
# CODEX_HOME is taken from the environment. Adapted from dev/inbox/bl1/run.sh and judge.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
CMD="$1"; shift
# Which full run: si8f was made on candidate v6, si8g on v9, si8h on the proposed text
# (dev/inbox/si8/fullruns.py). Logs of si8f and si8g have no label in their names; later ones have.
PFX="${SI8_FULL:-si8f}"
LOGDIR="$ROOT/eval/reports/raw/si8-logs"
LOGTAG=""; case "$PFX" in si8f|si8g) ;; *) LOGTAG="-$PFX" ;; esac
mkdir -p "$LOGDIR"
export CTC_CLAUDE_MODEL=claude-opus-5-5 CTC_CLAUDE_EFFORT=xhigh
export CTC_GPT_MODEL=gpt-6.3-astra CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-xhigh

if [ "$CMD" = run ]; then
  MODEL="$1"; SKILL_PATH="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; shift 2
  export CTC_SKILL="$SKILL_PATH"
  cd "$ROOT"
  lane() {
    local fam ids args
    for fam in ${1//,/ }; do
      ids=$(grep -hoE "id: G-$fam-[0-9]+" eval/gold/*.yaml | grep -oE "G-$fam-[0-9]+" | sort -u)
      args=()
      for c in $ids; do args+=(--case-id "$c"); done
      uv run tools/ctc_eval.py run --model "$MODEL" --run-id "$PFX-$MODEL-$fam" "${args[@]}" \
        >> "$LOGDIR/full-run$LOGTAG-$MODEL-$fam.log" 2>&1
    done
  }
  pids=()
  for l in "$@"; do lane "$l" & pids+=($!); done
  fail=0
  for p in "${pids[@]}"; do wait "$p" || fail=1; done
  echo "done: $MODEL $* (any non-zero exit: $fail)"
  for fam in A L P R S T; do
    n=$(ls "$ROOT/eval/reports/raw/$PFX-$MODEL-$fam" 2>/dev/null | wc -l | tr -d ' ')
    echo "$PFX-$MODEL-$fam: $n output(s)"
  done
  grep -hE "^ERROR|^FAIL" "$LOGDIR"/full-run"$LOGTAG"-"$MODEL"-*.log | sort | uniq -c
  exit 0
fi

if [ "$CMD" = judge ]; then
  JUDGE="$1"; shift
  unset CTC_SKILL
  cd "$ROOT"
  for run in "$@"; do
    # two judges may read one bundle; it is rebuilt only when it is missing
    if [ ! -f "eval/reports/bundle-$run.json" ]; then
      uv run tools/ctc_eval.py bundle --run-id "$run" > "$LOGDIR/bundle-$run.log" 2>&1
    fi
  done
  pids=()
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
  exit 0
fi

echo "usage: $0 run MODEL SKILL_PATH LANE ... | judge JUDGE RUN_ID ..." >&2
exit 2
