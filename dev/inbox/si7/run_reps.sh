#!/usr/bin/env bash
# Run si7 probes or gold cases on one frozen SKILL.md with one model, several replicates in parallel,
# and wait for all.
#
# usage: dev/inbox/si7/run_reps.sh MODEL VARIANT SKILL_PATH KIND FIRST LAST [CASE_ID ...]
#   MODEL: claude | gpt | gemini
#   KIND:  probe (cases from dev/inbox/si7/probes) | gold (cases from eval/gold)
#          | full (the same, kept apart for a run of the whole corpus)
#          | selfhost (the one case in dev/inbox/si7/selfhost/cases-VARIANT, from selfhost/make_case.py)
# Writes eval/reports/raw/si7-KIND-VARIANT-rK/<case>.<MODEL>.json for K = FIRST..LAST. The three
# models share a run directory; existing outputs are kept. With no CASE_ID, every case is run.
#
# Models are pinned here: claude-opus-5-5, gpt-6.2-sol at effort high, gemini-4-neon-high.
# `codex` and `agy` do not start inside the Claude Code sandbox, so run this outside it for gpt and
# gemini. CODEX_HOME is taken from the environment.
# Run it with the harness's run_in_background. Adapted from dev/inbox/si6/rep_probe.sh.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
MODEL="$1"; VAR="$2"; SKILL_PATH="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
KIND="$4"; FIRST="$5"; LAST="$6"; shift 6
LOGDIR="$ROOT/eval/reports/raw/si7-logs"
mkdir -p "$LOGDIR"
export CTC_SKILL="$SKILL_PATH"
export CTC_CLAUDE_MODEL=claude-opus-5-5
export CTC_GPT_MODEL=gpt-6.2-sol CTC_GPT_EFFORT=high
export CTC_GEMINI_MODEL=gemini-4-neon-high
cd "$ROOT"
extra=()
if [ "$KIND" = probe ]; then extra=(--cases-dir dev/inbox/si7/probes); fi
if [ "$KIND" = selfhost ]; then extra=(--cases-dir "dev/inbox/si7/selfhost/cases-$VAR"); fi
args=()
for c in "$@"; do args+=(--case-id "$c"); done
pids=()
k=$FIRST
while [ "$k" -le "$LAST" ]; do
  uv run tools/ctc_eval.py run --model "$MODEL" --run-id "si7-$KIND-$VAR-r$k" \
    ${extra[@]+"${extra[@]}"} ${args[@]+"${args[@]}"} \
    > "$LOGDIR/$KIND-$VAR-$MODEL-r$k.log" 2>&1 &
  pids+=($!)
  k=$((k+1))
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "done: $MODEL $KIND $VAR r$FIRST..r$LAST (any non-zero exit: $fail)"
grep -hE "deterministic failure|^ERROR|^FAIL" "$LOGDIR/$KIND-$VAR-$MODEL-"r*.log | sort | uniq -c
