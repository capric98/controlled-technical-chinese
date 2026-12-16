#!/usr/bin/env bash
# bl1 — a helper lane for a slow model: run the cases of a gold family from the last one down, one
# call at a time, while a lane of run.sh works through the same family from the first one up.
#
# usage: dev/inbox/bl1/run_desc.sh MODEL FAMILY [FAMILY ...]     (families side by side)
# An output that exists is kept, so the two lanes meet in the middle. If both start the same case at
# the same moment the model is called twice and the later answer is the one kept.
# (Added 2026-12-16, decision 016: the sentence above describes bl1 as it ran. `run` now keeps the
# first answer written and discards the later one.)
# Same pins, same run directories and same sandbox note as run.sh.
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
  local fam="$1" c
  for c in $(grep -hoE "id: G-$fam-[0-9]+" eval/gold/*.yaml | grep -oE "G-$fam-[0-9]+" | sort -ur); do
    if [ -f "eval/reports/raw/bl1-$MODEL-$fam/$c.$MODEL.json" ]; then continue; fi
    uv run tools/ctc_eval.py run --model "$MODEL" --run-id "bl1-$MODEL-$fam" --case-id "$c" \
      >> "$LOGDIR/run-$MODEL-$fam-desc.log" 2>&1
  done
}

pids=()
for fam in "$@"; do lane "$fam" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
echo "done (descending): $MODEL $*"
for fam in "$@"; do
  echo "bl1-$MODEL-$fam: $(ls "$ROOT/eval/reports/raw/bl1-$MODEL-$fam" 2>/dev/null | wc -l | tr -d ' ') output(s)"
done
