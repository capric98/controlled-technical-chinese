#!/usr/bin/env bash
# bl1 — one full run of the gold corpus on the root SKILL.md with one model, in lanes, and wait for all.
#
# usage: dev/inbox/bl1/run.sh MODEL LANE [LANE ...]
#   MODEL: claude (claude-opus-5-5, effort xhigh) | gpt (gpt-6.3-astra, effort high)
#          | gemini (gemini-4-neon-xhigh) — the maintainer's lineup of 2026-12-15
#   LANE:  gold families joined by commas, run one after another inside the lane: A | L,P,S | ...
#          Lanes run side by side.
# Writes eval/reports/raw/bl1-MODEL-FAMILY/<case>.MODEL.json. One run directory per model and family,
# so that each can be bundled and judged as soon as it is complete. An output that exists is kept:
# running the same command again fills only what is missing.
# None of the three CLIs works inside the Claude Code sandbox; run this outside it.
# CODEX_HOME is taken from the environment. Run it with the harness's run_in_background.
# Adapted from dev/inbox/si7/run_reps.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
MODEL="$1"; shift
LOGDIR="$ROOT/eval/reports/raw/bl1-logs"
mkdir -p "$LOGDIR"
export CTC_CLAUDE_MODEL=claude-opus-5-5 CTC_CLAUDE_EFFORT=xhigh
export CTC_GPT_MODEL=gpt-6.3-astra CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-xhigh
unset CTC_SKILL
cd "$ROOT"

lane() {
  local fam ids args
  for fam in ${1//,/ }; do
    ids=$(grep -hoE "id: G-$fam-[0-9]+" eval/gold/*.yaml | grep -oE "G-$fam-[0-9]+" | sort -u)
    args=()
    for c in $ids; do args+=(--case-id "$c"); done
    uv run tools/ctc_eval.py run --model "$MODEL" --run-id "bl1-$MODEL-$fam" "${args[@]}" \
      >> "$LOGDIR/run-$MODEL-$fam.log" 2>&1
  done
}

pids=()
for l in "$@"; do lane "$l" & pids+=($!); done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "done: $MODEL $* (any non-zero exit: $fail)"
for fam in A L P R S T; do
  n=$(ls "$ROOT/eval/reports/raw/bl1-$MODEL-$fam" 2>/dev/null | wc -l | tr -d ' ')
  echo "bl1-$MODEL-$fam: $n output(s)"
done
grep -hE "^ERROR|^FAIL" "$LOGDIR"/run-"$MODEL"-*.log | sort | uniq -c
