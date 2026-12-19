#!/usr/bin/env bash
# Run si8 probes or gold cases on one frozen SKILL.md with one model, several replicates in parallel,
# and wait for all.
#
# usage: dev/inbox/si8/run_reps.sh MODEL VARIANT SKILL_PATH KIND FIRST LAST [CASE_ID ...]
#   MODEL: claude | gpt | gemini
#   KIND:  probe (cases from dev/inbox/si8/probes) | gold (cases from eval/gold)
#          | full (the same, kept apart for a run of the whole corpus)
#          | selfhost (the one case in dev/inbox/si8/selfhost/cases-VARIANT)
# Writes eval/reports/raw/si8-KIND-VARIANT-rK/<case>.<MODEL>.json for K = FIRST..LAST. The three
# models share a run directory, one process per model and replicate; existing outputs are kept.
# With no CASE_ID, every case is run.
#
# Models are pinned here to the maintainer's lineup of 2026-12-15: claude-opus-5-5 at effort xhigh,
# gpt-6.3-astra at effort high, gemini-4-neon-xhigh.
# None of the three CLIs works inside the Claude Code sandbox; run this outside it.
# CODEX_HOME is taken from the environment.
# Run it with the harness's run_in_background. Adapted from dev/inbox/si7/run_reps.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
MODEL="$1"; VAR="$2"; SKILL_PATH="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
KIND="$4"; FIRST="$5"; LAST="$6"; shift 6
LOGDIR="$ROOT/eval/reports/raw/si8-logs"
mkdir -p "$LOGDIR"
export CTC_SKILL="$SKILL_PATH"
export CTC_CLAUDE_MODEL=claude-opus-5-5 CTC_CLAUDE_EFFORT=xhigh
export CTC_GPT_MODEL=gpt-6.3-astra CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-xhigh
cd "$ROOT"
extra=()
if [ "$KIND" = probe ]; then extra=(--cases-dir dev/inbox/si8/probes); fi
if [ "$KIND" = selfhost ]; then extra=(--cases-dir "dev/inbox/si8/selfhost/cases-$VAR"); fi
args=()
for c in "$@"; do args+=(--case-id "$c"); done
pids=()
k=$FIRST
while [ "$k" -le "$LAST" ]; do
  uv run tools/ctc_eval.py run --model "$MODEL" --run-id "si8-$KIND-$VAR-r$k" \
    ${extra[@]+"${extra[@]}"} ${args[@]+"${args[@]}"} \
    > "$LOGDIR/$KIND-$VAR-$MODEL-r$k.log" 2>&1 &
  pids+=($!)
  k=$((k+1))
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "done: $MODEL $KIND $VAR r$FIRST..r$LAST (any non-zero exit: $fail)"
grep -hE "deterministic failure|^ERROR|^FAIL" "$LOGDIR/$KIND-$VAR-$MODEL-"r*.log | sort | uniq -c
