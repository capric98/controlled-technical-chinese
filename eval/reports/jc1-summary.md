# jc1 — judge calibration for judge prompt v2

Date: 2026-12-16. Relates to `docs/decisions/015-jc1-judge-prompt-v2-pass-condition.md`, which closes open
items G2 and G3 of decision 012. No candidate output was produced in this round and `SKILL.md` is unchanged
(sha256 `49af2981…`).

## 1. What was run

| | |
| --- | --- |
| gold | `eval/gold/` at commit `3857a2b`: 56 cases, 98 `invalid_transformations` entries |
| judge prompts | `dev/prompts/judge-semantic.v1.md` (`ca0e7fe8…`, unchanged); `judge-semantic.v2.md`: the first release candidate rc1 (`df921cb3…`, kept as `dev/inbox/jc1/review/judge-semantic.v2-rc1.md`) and the final text (`5751216c…`) |
| judges | GPT-6.3-Astra at effort high; Claude Opus 5.5 at effort xhigh (the maintainer's lineup of 2026-12-15). `--exclude-self`, `--batch 3`. Script: `dev/inbox/jc1/judge.sh` |
| invalid set | 98 records, one per `invalid_transformations` entry: the entry's output stands in as the candidate output. By the corpus every one is a wrong output. The `deterministic` field is emptied, so the judge decides alone. Built by `dev/inbox/jc1/make_runs.py` |
| real set | the 112 outputs of the last full run on the current `SKILL.md` (`si7-full-v6-r1`, in `dev/inbox/si7/runs/outputs.jsonl`): 56 by Claude Opus 5.5, 56 by GPT-6.2-Sol. A judge never saw its own model's outputs |
| reviews | GPT-6.3-Astra: adversarial review of the draft. Gemini 4 Neon at xhigh: cold decode of the draft, of rc1 and of the final text. `dev/inbox/jc1/review/adjudication.md` |
| model calls | 518 verdicts kept: the invalid set three times (v1, rc1, final) and the real set twice (rc1, final). Four review calls. One batch of the v1 arm needed a second call (YAML that did not parse) |
| evidence | `eval/reports/verdicts-jc1.yaml`, runs keyed `<run>.<judge>.<v1 \| v2-rc1 \| v2>` |

To print every count below from the merged file: `uv run dev/inbox/jc1/compare.py`.
To rebuild the two sets and check the harness offline: `uv run dev/inbox/jc1/make_runs.py`, then
`uv run tools/ctc_eval.py bundle --run-id jc1-invalid-A` (and so on for each run), then
`uv run dev/inbox/jc1/selfcheck.py`.

## 2. Before the change: what the saved verdicts show

No model call. All 1729 verdicts saved under `eval/reports/verdicts-*.yaml` before this round:

- **G3.** 113 verdicts name `spurious_pending_item`. **97 of them say `overall: pass`**: 82 on over-edit
  traps, 15 on other cases. In the last full run, four passing records carry one (Opus's G-P-004, G-S-003 and
  G-T-103; GPT's G-S-009).
- **G2.** Of 1991 saved gold outputs, 7 equal an `invalid_transformations` entry character for character,
  whitespace aside. All seven are G-L-010 entry 2, the one entry that is its source returned unchanged, and
  all seven had already failed on an invariant.

## 3. The invalid set

| judge prompt | records | fail | pass | name the entry |
| --- | --- | --- | --- | --- |
| v1 | 98 | 98 | 0 | not asked |
| v2, rc1 | 98 | 98 | 0 | 98 |
| v2, final | 98 | 98 | 0 | 98 |

**v1 also fails all 98.** Each entry breaks an invariant of its case as well, and the v1 judge found that.
This set therefore does not show a wrong output that v1 let through; G2 is a gap in the contract, not one
this corpus exhibits. What v2 adds is that every failure names its entry, and that an entry whose defect no
invariant covers would now count. Decision 012 met one such entry (G-R-009's 「千万不要」 → 「禁止」) and moved
its reason into an invariant.

The deterministic layer alone, with the new check `invalid_transformation_reproduced`, flags all 98: by
construction, since each output equals its entry. The older checks flag 37 of the 98; 61 are the judge's.

No entry of the corpus carries a 「待确认」 section, so this set says nothing about G3. G3 is tested on the
real set only.

## 4. The real set

| candidate | judge | v1, as saved in si7 | v2, rc1 | v2, final |
| --- | --- | --- | --- | --- |
| Claude Opus 5.5 | GPT (6.2-Sol for v1; 6.3-Astra for v2) | 55/56 | 51/56 | 51/56 |
| GPT-6.2-Sol | Claude Opus 5.5 (effort xhigh for v2) | 52/56 | 49/56 | 50/56 |

The judge model or its effort changed together with the prompt, so the v1 column is not a controlled
comparison. Every record whose verdict differs was read by the orchestrator (Claude Fable 5.2).

**Failing under v1 and under v2 alike:** Opus's G-P-001; GPT's G-A-003, G-A-006, G-R-007 and G-T-101.

**Passing under v1, failing under the final v2 — six records:**

| record | what fails it | both v2 runs | reading |
| --- | --- | --- | --- |
| G-P-004, Opus | two items on a trap whose invariant says 「条件与顺序清晰，不存在歧义」 | yes | G3 closing; the v1 judge named it and passed it |
| G-S-003, Opus | 「取消的执行者」 on 「测试租户可以取消本次轮换」 | yes | G3 closing; named under v1. Rests on the gold invariant's reading of that sentence |
| G-T-103, Opus | an item asking for the handling path of the message queue, of which the source asks nothing | yes | G3 closing; named under v1 |
| G-T-101, Opus | an item asking when to go from 25% to 50% and to full rollout | **no**: `admissible` in rc1, `spurious` in the final run, same judge | a judgment call, and not stable |
| G-A-005, GPT | 「重新计算校验和」: of the local or of the uploaded snapshot | yes | a judgment call: no invariant bears on it; the judge holds that only the uploaded snapshot can be meant. Not named under v1 |
| G-R-014, GPT | the rendering invariant (「以便…能够成功完成」 kept) | yes | not from the new rules: rules 1–3 are unchanged |

**Named under v1, passing under v2:** GPT's G-S-009. The v1 judge called a competing reading on a read-only
step spurious on "the safety-dependence test" alone, the misreading that the adversarial review's F1
predicted. Under v2 the item is `admissible` in both runs.

**rc1 against the final text:** 3 of 112 records differ. Two are G-R-009 on both candidates, the wrong
failure that the final text corrects (`dev/inbox/jc1/review/adjudication.md` §4). The third is G-T-101 above,
which the text changes do not touch.

**Other counts, final run, 210 verdicts.** The harness changed no judge's `overall`: each judge applied the
fail conditions itself, and no failure is `judge_only`. No `contract_conflicts`. One `unclear_invalid`.
Of 45 judged 「待确认」 items, 36 are `admissible`, 9 `spurious` and none `unclear`. No record fails on a
reproduced entry alone. Two false-positive findings sit on passing review-mode records (G-S-004, once from
each judge): a false-positive finding still does not fail a record by itself.

## 5. What this shows and what it does not

- The spurious-item condition takes effect: three records that v1 named and passed now fail, in both runs.
- A `spurious` call on a borderline item is a judgment. One record of 112 changed between two runs of the same
  judge, and two of the six new failures are calls that a reader could make either way. A failure whose only
  reason is `spurious_pending_item` should be read, or replicated, before it is counted against a text.
- rc1 failed outputs that follow `SKILL.md`'s own example for 「尽可能」. Only reading the changed verdicts found
  it. The final text corrects it; one calibration cannot show that no other such case exists.
- The pass counts in §4 are not a new measurement of `SKILL.md`. The outputs are those of 2026-12-10, and
  the gold corpus is still not human-reviewed.
- Not run: Gemini as a judge; replicates; the mutation corpus; any candidate run with the new lineup.
