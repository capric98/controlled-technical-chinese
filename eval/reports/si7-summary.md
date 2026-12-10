# si7 — three-model iteration on decision 012: the system-description exemption, the omitted actor after a handoff, 「以上」「以下」

- **Status:** complete. The maintainer accepted v6 as decision 013 on 2026-12-10; `SKILL.md` is v6.
- **Date:** 2026-12-10
- **Orchestrator:** Claude Fable 5.2 (this session). The maintainer's instructions, verbatim:
  「这次用一下GPT-6.2-Sol、Gemini 4 Neon」; 「OK，你自行判断就好，我去睡觉了」; 「LGTM，完成后可以提交到main」; and, shown the G-R-007 result, 「保留新版」.
- **Relates to:** `docs/decisions/012-gr1-gold-audit-maintainer-rulings.md` (open items G10, G11),
  `docs/decisions/013-si7-system-description-exemption-handoff-actor-boundary-words.md`
- **Evidence:** `dev/inbox/si7/` (probes, decisions and scorer; candidates and `cand/build.py`; reviews and the
  adjudication; self-hosting cases; `runs/outputs.jsonl`). Verdicts are in `eval/reports/verdicts-si7.yaml`.

## 1. Question

Decision 012 amended seven gold cases and its run left two failing:

- **G10** — the omitted actor after "verb + other party" is reported in review mode and not raised in rewrite
  mode (G-A-001 0/3; G-P-005 2/3).
- **G11** — 「以上」「以下」 are raised about half the time (G-L-010 1/3).

si7 asks why, on three models, and changes text only where a pre-registered probe or a review fails.

## 2. Setup

| item | value |
| --- | --- |
| baseline | `SKILL.md` at f26371c (si6 v5, 232 lines, sha256 `ed1de342…`), frozen at `dev/inbox/si7/base/SKILL.md` |
| candidate runs | `tools/ctc_eval.py run` with `CTC_SKILL`: `claude -p --model claude-opus-5-5`; `codex exec -m gpt-6.2-sol -c model_reasoning_effort=high -s read-only`; `agy -p --model gemini-4-neon-high`. Scripts: `dev/inbox/si7/run_reps.sh` |
| semantic judge | cross-model, `--exclude-self`: GPT-6.2-Sol judges Opus's outputs, Opus judges GPT's. `dev/prompts/judge-semantic.v1.md` unchanged, `--batch 3`. Script: `judge_runs.sh` |
| probes | 39 in `dev/inbox/si7/probes/probes.yaml`, in five batches, each registered before its first output (table below). Runs per probe per version: Opus 3, GPT 2, Gemini 2 (v6: 1). Scored on surface features by `probes/score.py`; every parser miss and edited body read by hand |
| product decisions | one by the maintainer (M1), eight by the orchestrator under delegation (O1–O8), four left open (Q1–Q4): `probes/resolutions.yaml` |
| candidates | v1a, v1b, v2, v3, v4, v5, v6 and two ablations of v6, built from the baseline by exact replacement in `cand/build.py` |
| reviews | GPT-6.2-Sol at effort xhigh: formal answers to the product questions, adversarial review of v4, cold decode of v4 and of v6. Gemini 4 Neon: Chinese-reader answers (two rounds), naturalness review of v4. Each ran in an empty directory with its context inline (`ask.sh`) |
| gold | nine cases replicated on base and v6; the full corpus once on v6 with Opus and with GPT; G-R-007 replicated further |
| model calls | 1 666 candidate outputs in 71 runs (Opus 986, GPT 455, Gemini 225): 1261 probe outputs, 288 gold replicates, 112 in the two full runs, 5 self-hosting reviews. 218 judge verdicts kept (a run judged twice keeps the later file). 7 review calls |

Probe registration:

| batch | probes | registered (CST) | sha256 of `probes.yaml` | before |
| --- | --- | --- | --- | --- |
| 1 | AC-01–AC-11, BD-01–BD-09, five copied from si6 | 04:11:59 | `3a65e82c…` | any si7 output |
| 2 | AC-12, AC-13, AC-15, PM-01 | 04:29:32 | `07741ca5…` | any v2 output |
| 3 | AC-16–AC-19 (held out) | 04:41:24 | `332afb39…` | any v4 output |
| 4 | AC-20, AC-21, AC-22, BD-10 (the reviewers' counterexamples to v4) | 04:56:57 | `578a6db5…` | any v5 output |
| 5 | AC-23, AC-24 (held out) | 09:06:00 | `7fa50e7d…` | any v6 output |

## 3. Baseline

The same ambiguity is raised where the reader acts and passed over where the text describes system behaviour:

| | where the reader acts | in a description of system behaviour |
| --- | --- | --- |
| omitted actor after a handoff | AC-03: Opus 3/3, GPT 2/2, Gemini 2/2 | AC-01: Opus 0/3, GPT 0/2, Gemini 2/2 |
| 「3 次以上」 | BD-01: Opus 3/3, GPT 1/2, Gemini 2/2 | BD-03: Opus 0/3, GPT 0/2, Gemini 2/2 |

- **Review mode** (AC-02, the text of AC-01): 0/3, 0/2, 0/2. No model reports it.
- **Gold, cross-judged:** G-A-001 0/3 (Opus), 0/2 (GPT); G-L-010 2/3, 0/2; G-P-005 1/3, 1/2.
- **Boundaries:** the probes that expect no item pass on Opus (50/51) and on Gemini but for a body edit on AC-17
  (0/2); the five from si6 pass on Opus and Gemini.
- **GPT-6.2-Sol edits text it should return unchanged.** It rewrites OR-01 in both runs, AC-15 in both and AC-05
  in one, with no rule triggered.

`spec/rules.v0.yaml` says that in a description of system behaviour a missing criterion or threshold is not
raised. `SKILL.md` §5 lists the case under 「不算真歧义」, which also takes in a competing reading. Gold G-A-001
and G-L-010 both describe system behaviour.

## 4. Decisions

- **M1 (maintainer):** GPT-6.2-Sol and Gemini 4 Neon take part.
- **O1:** the exemption covers a missing criterion or threshold only. Both reviewers agree.
- **O2:** the boundary of a continuous quantity (BD-09) is raised. Both reviewers agree.
- **O3, O4:** the registered expectations of AC-08 (imperative steps) and AC-13 (「自己本地的」) stand. On AC-08
  the formal review says "raise" and the Chinese reader "none". On AC-13 the orchestrator first doubted its own
  expectation and the Chinese reader confirmed it.
- **O5–O8, not decided:** 「并」 (Q1), a person as the other party (Q2), standard mode (Q3), a boundary inside a
  permission condition (Q4).

## 5. Iterations

- **v1a, v1b (the exemption only).** BD-03 0/3 → 3/3 and BD-09 1/3 → 3/3 on Opus with either wording. AC-01 and
  AC-02 stay 0/3: the exemption was not what kept the actor silent. v1b, which restructures the paragraph,
  raises ZA-01's omitted object once.
- **v2 (adds the handoff paragraph).** Every target passes on Opus: AC-01, AC-02 3/3; gold G-A-001 0/3 → 3/3.
  AC-15 and AC-13 fail 0/3: the paragraph is applied as a general heuristic.
- **v3 (「另一个系统组件」).** No change on AC-15 or AC-13; AC-04 draws an item on the sentence after 「并」.
- **v4 (four hard exclusions).** AC-15 3/3; held-out AC-16, AC-18, AC-19 3/3. On GPT, 「3 次以上」 in an instruction
  is not raised (BD-01, BD-02 0/2). The naturalness review scores the paragraph 2 of 5; the adversarial review
  shows that each hard exclusion silences a real ambiguity.
- **v5 (the exclusions as defaults; 「N 以上」「N 以下」 named in CTC-L004; 「执行者」 for 「施事」).** GPT's BD-01
  and BD-02 → 2/2. Gemini passes every probe. GPT raises an actor on AC-17 and AC-22 in 2/2.
- **v6 (two phrases in the defaults).** Both close on GPT; held-out AC-23 and AC-24 pass.

## 6. Results on the final candidate (v6)

### Probes

Full table, every version: `dev/inbox/si7/probes/summary-table.md`.

| group | Opus base | Opus v6 | GPT base | GPT v6 | Gemini base | Gemini v5 | Gemini v6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12 probes that expect an item or finding | 23/36 | 36/36 | 14/24 | 24/24 | 16/18 (9 probes) | 24/24 | 12/12 |
| 17 probes that expect none | 50/51 | 51/51 | 30/34 | 31/34 | 20/22 (11 probes) | 30/30 | 17/17 |
| 5 regression probes from si6 | 15/15 | 15/15 | 8/10 | 10/10 | 10/10 | 10/10 | 5/5 |

- GPT's three misses on v6 are body edits with no item raised (AC-15 twice, AC-17 once), as on the baseline.
- Measure-only probes, how often the item is raised on v6 (Opus, GPT): AC-04 (「并」) 0/3, 0/2; AC-06 (a notified
  person) 0/3, 2/2; AC-11 (standard mode) 3/3, 2/2; BD-08 (standard mode) 3/3, 2/2; PM-01 (a permission
  condition) 0/3, 0/2.

### Gold

- **Replicates**, nine cases, cross-judged:

  | | base | v6 |
  | --- | --- | --- |
  | Opus (judge: GPT) | 21/27 | 27/27 |
  | GPT (judge: Opus) | 11/18 | 16/18 |
  | Gemini (judge: Opus) | not run | 9/9, one run |

  | case | base (Opus, GPT) | v6 (Opus, GPT) |
  | --- | --- | --- |
  | G-A-001 | 0/3, 0/2 | 3/3, 2/2 |
  | G-L-010 | 2/3, 0/2 | 3/3, 2/2 |
  | G-P-005 | 1/3, 1/2 | 3/3, 2/2 |
  | G-A-003 | 3/3, 0/2 | 3/3, 0/2 |
  | G-A-002, G-L-011, G-S-001, G-R-012, G-P-007 | all pass | all pass |

- **Full run**, 56 cases:

  | | deterministic errors | judged pass | naturalness | severe over-edit |
  | --- | --- | --- | --- | --- |
  | Opus (judge: GPT) | 0 | 55/56 | 4.70 | 0 |
  | GPT (judge: Opus) | 1 | 52/56 | 4.68 | 2 |

  - Opus's miss is G-P-001: the output names example metrics (「如错误率、延迟、告警」) inside a 「待确认」 item. The
    baseline text's saved output does the same and was passed by the Opus judge in si6.
  - GPT's misses: G-A-003 and G-A-006 (edits to a trap's body; both fail on its baseline too), G-T-101 (merges
    「金丝雀发布」 into 「灰度发布」, caught by the protected token; 1 of 2 on its baseline) and G-R-007.

### Registered failure: G-R-007 on GPT-6.2-Sol

「备份数据库后，将流量路由至备用集群。」, review mode; gold expects no finding. Runs that report the backup's
missing success criterion (CTC-P003, WARNING):

| | GPT | Opus |
| --- | --- | --- |
| base | 1/8 | — |
| v6 | 5/7 | 0/7 |
| v6 without E1v (E3w, E2) | 2/6 | — |
| v6 with E1v alone | 2/6 | — |

Gemini 4 Neon: 0/1 on v6. Both ablations raise GPT's rate, so no single edit is the cause. No wording was tried
against it.

### Gates, format and self-hosting

- `tools/compare_skill.py` base → v6: every hard gate passes (`cand/gate-v6.json`). 13 834 → 14 164 characters
  (+2.4%), 232 → 234 lines.
- `tools/check_skill.py`: 0 errors, 0 warnings. `skills-ref validate` on the packaged layout: `Valid skill`.
- Self-hosting: Opus two runs each on base and v6, GPT one run on v6. No finding concerns the three edits.

### Reviews

`dev/inbox/si7/review/adjudication.md`.

- **Naturalness of v4:** E1s 3 of 5, E3d 2 of 5. Every wording point is taken in v5.
- **Adversarial review of v4:** `revise` on both edits. Taken: the exclusions become defaults; the clause
  extending 「并」 to the next sentence goes; the two named readings become examples. Not taken: restructuring
  the list item; "may consider" in place of defaults.
- **Cold decode of v6:** matches the intent on every probe. Two forks: 「自己的」 follows whoever acts (1(f));
  the sentence after a 「并」 predicate (1(c)).

## 7. Open items

- **For the maintainer:** Q1 (「并」), Q2 (a person as the other party), Q3 (standard mode), Q4 (a boundary inside
  a permission condition). Each has the orchestrator's recommendation in `probes/resolutions.yaml`.
- **Registered failure:** 36 — G-R-007 on GPT-6.2-Sol.
- **New (decision 013):** 37 (「自己的」), 38 (the sentence after 「并」), 39 (GPT edits trap bodies and merges
  terms), 40 (G-P-001: the judges disagree), 41 (CTC-P004 against CTC-L001), 42 (GPT's thirteen self-hosting
  findings).
- 012's G1, G10 and G11 are resolved. The rest of 006–012 stays open.

## 8. Harness notes

- `tools/ctc_eval.py` takes `CTC_GPT_MODEL`, `CTC_GPT_EFFORT` and `CTC_GEMINI_MODEL`; `codex exec` gets an empty
  stdin. Defaults are unchanged.
- `codex` and `agy` do not start inside the Claude Code sandbox; their runs were made outside it. `claude -p`
  cannot refresh its login token inside the sandbox.
- The dcg hook blocks redirects to computed paths and heredocs with backticks, as in si6.
- Gemini 4 Neon is slow (one to two minutes a probe) and reached its quota once; its first v6 launch produced
  nothing and the second was cut to one run. Its v4 run was stopped at a third and superseded by v5.
- The session reached Claude's usage limit during v5; three gold cases of Opus's v5 replicate errored and were
  not rerun, v6 having replaced v5.
- The scorer was corrected three times: 「还是」 counted as asking who (AC-08); GPT's 「## 待确认」 heading and
  colon-less bold field names; Opus's 「**ERROR · CTC-A005**」 heading.

## 9. Limitations

- The maintainer's acceptance came before the G-R-007 result; shown it, the maintainer kept v6.
- O1–O8 are the orchestrator's decisions. On every product question it stated a recommendation.
- Gemini ran v6 once and has no gold baseline. GPT and Gemini ran two replicates elsewhere; Opus three.
- GPT has a baseline for 12 of the 56 gold cases only.
- The wording reviews are of v4; only the cold decode was repeated on v6.
- Probe scores are surface features.
- The gold corpus is not human-reviewed. Seven of its cases carry the maintainer's rulings of decision 012.
- Activation is not tested: the harness loads the whole skill.
