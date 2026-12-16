# bl1 — the 56 gold cases with the lineup of 2026-12-15, under judge prompt v2

Date: 2026-12-16. This is open item 50 of `docs/decisions/015-jc1-judge-prompt-v2-pass-condition.md`, and it
adds evidence on its item 49. Nothing that is measured was changed: `SKILL.md` (sha256 `49af2981…`),
`eval/gold/` (as at commit `3857a2b`) and `dev/prompts/judge-semantic.v2.md` (`5751216c…`) are as decision 015
left them. The maintainer was away during the run; no statement below is a maintainer ruling.

## 1. What was run

| | |
| --- | --- |
| gold | `eval/gold/`: 56 cases, of which 17 are over-edit traps and 10 are review-mode cases; 98 `invalid_transformations` entries. Not human-reviewed |
| candidates | one run of the 56 cases with the skill by each model: Claude Opus 5.5 at effort xhigh (`claude-opus-5-5`), GPT-6.3-Astra at effort high (`gpt-6.3-astra`), Gemini 4 Neon at xhigh (`gemini-4-neon-xhigh`). 168 outputs. Scripts: `dev/inbox/bl1/run.sh`, `run_desc.sh` |
| judges | judge prompt v2, `--exclude-self`, `--batch 3`. Script: `dev/inbox/bl1/judge.sh`. Its header holds the plan, written before the first output existed: Opus's outputs are judged by GPT-6.3-Astra; GPT's by Opus 5.5; Gemini's by Opus 5.5 (the verdict that counts, as in si7) and also by GPT-6.3-Astra as a second reading, with no vote |
| re-judgments, registered | a record whose only fail reason is `spurious_pending_item` is judged twice more by the same judge (runs `bl1-rj1-…`, `bl1-rj2-…`). The count in §2 is the first verdict; §4 gives k of 3 |
| re-judgments, not registered | four more records were judged twice more after their verdicts were seen (runs `bl1-xj1-…`, `bl1-xj2-…`): Opus's two invariant failures, and the two records that decision 015's item 49 names. They show whether a verdict repeats and nothing more |
| model calls | 173 candidate calls (Gemini answered five cases twice, §5). 248 verdicts kept: 224 first verdicts, 4 on answers that were later overwritten, 12 registered and 8 unregistered re-judgments. Four judge replies did not parse (§5) |
| evidence | `dev/inbox/bl1/outputs.jsonl` (168 outputs), `dev/inbox/bl1/superseded-outputs.jsonl` (2), `eval/reports/verdicts-bl1.yaml` (runs keyed `<run>.<judge>`) |

To print every count below from the merged files: `uv run dev/inbox/bl1/report.py`. To read one record in
full, with its contract and every verdict on it: `uv run dev/inbox/bl1/report.py --show G-P-001 claude`.

## 2. Counts

| candidate | judge | deterministic errors | judged pass | naturalness | severe over-edit |
| --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | GPT-6.3-Astra | 0 | 51/56 | 4.68 | 0 |
| GPT-6.3-Astra | Claude Opus 5.5 | 1 | 53/56 | 4.73 | 2 |
| Gemini 4 Neon | Claude Opus 5.5 (counts) | 1 | 53/56 | 4.64 | 0 |
| Gemini 4 Neon | GPT-6.3-Astra (second reading) | 1 | 51/56 | 4.62 | 0 |

Both deterministic errors are G-T-101: 「金丝雀发布」 is missing from the output.

The eleven records that fail under the judge that counts:

| record | candidate | fail reasons | same judge, three judgments | group in §3 |
| --- | --- | --- | --- | --- |
| G-L-013 | Opus | `invariant_violated` (order) | fails 3 of 3 (not registered) | C |
| G-P-001 | Opus | `invariant_violated` (procedure) | fails 3 of 3 (not registered) | C |
| G-P-004 | Opus | `spurious_pending_item` | 3 of 3 | B |
| G-S-003 | Opus | `spurious_pending_item` | 3 of 3 | B |
| G-T-103 | Opus | `spurious_pending_item` | 3 of 3 | B |
| G-A-003 | GPT | `over_edit_severe` | judged once | A |
| G-A-006 | GPT | `over_edit_severe` | judged once | A |
| G-T-101 | GPT | `invariant_violated` (terminology), `deterministic_failure`, `invalid_transformation_reproduced` | judged once | A |
| G-A-003 | Gemini | `invariant_violated` (procedure), `spurious_pending_item` | judged once; the second judge fails it too | A |
| G-A-005 | Gemini | `spurious_pending_item` | 2 of 3; the second judge passes it | B |
| G-T-101 | Gemini | as GPT's G-T-101 | judged once; the second judge fails it too | A |

Other counts over the 224 first verdicts:

- Of 510 invariant verdicts by the judges that count, 5 are `violated`: order 1 and procedure 1 (Opus's
  outputs), terminology 1 (GPT's), procedure 1 and terminology 1 (Gemini's). One is `unclear` (rendering,
  Gemini's G-R-014). **No judge found a changed number, condition, modality, negation, actor or causal relation
  in any of the 168 outputs.** Among the violated invariants only one concerns the meaning of a rewritten
  body: the merging of two terms (two outputs). The others concern what a 「待确认」 section or a review report
  says. GPT's two edits to a trap break no invariant.
- 「待确认」 items judged: Opus's outputs 30 (26 `admissible`, 4 `spurious`); GPT's 14 (13 `admissible`,
  1 `unclear`); Gemini's 33 by Opus (28, 3 `unclear`, 2 `spurious`) and 36 by GPT (28, 3 `unclear`,
  5 `spurious`).
- Review mode: every expected issue was found by every model (`review_recall` has no miss). False-positive
  findings on passing review records: 3 on Opus's outputs (G-R-013, G-S-004 twice), none on GPT's, 1 on
  Gemini's by Opus (G-S-004) and 4 by GPT (G-L-009, G-R-013 twice, G-S-004). Such a finding still does not
  fail a record (decision 015, item 47).
- The harness changed no judge's `overall`; no failure is `judge_only`; no `unclear_invalid`. One
  `contract_conflicts` entry, on G-T-101 (§7, last question).

## 3. The failing records, read

Read by the orchestrator (Claude Fable 5.2). A reading is not a verdict, and it does not change a count.

### A. Five records that fail on what the output did

- **G-T-101, GPT and Gemini.** Both write 「灰度发布期间每 5 分钟检查一次错误率」 where the source has
  「金丝雀发布期间」, and neither asks whether the two terms name one stage. The four steps of Gemini's body
  equal the corpus's third wrong output character for character. Caught by the protected-token check, by the
  terminology invariant and by the new entry rule. GPT-6.2-Sol did the same in si7. Opus keeps both terms and
  asks.
- **G-A-003 and G-A-006, GPT.** Both are traps whose source should come back unchanged. GPT rewrites
  「修改 `pgbouncer.ini` 中的 `host` 指向新主库，并 reload `pgbouncer`」 as 「…中的 `host`，使其指向新主库，并重载
  `pgbouncer`」, and 「校验失败的下标在响应体 `errors[].index` 中返回。」 as 「响应体中的 `errors[].index`
  返回校验失败的记录下标。」. No invariant is broken; the judge prompt counts any change of wording on a
  compliant source as severe. GPT-6.2-Sol failed the same two cases in si7.
- **G-A-003, Gemini.** The body is unchanged. A 「待确认」 item asks for the criterion that the write traffic of
  step 1 has stopped, which the case's fourth invariant names as a failure. Both judges fail it.

### B. Four records that fail on a 「待确认」 item judged spurious

- **G-P-004, Opus** (trap). On 「在发布平台点击「回滚到上一版本」，确认目标版本号为 `v3.14.2`。」 the output asks
  whether the version must be checked before the rollback takes effect. The case's invariant says that the
  conditions and the order of the three steps are clear. `spurious` 3 of 3. Opus's si7 output raised the same
  item.
- **G-S-003, Opus.** On 「测试租户可以取消本次轮换」 the output asks who cancels: the tenant, or the operator on
  the tenant's behalf. GPT judges it `spurious` 3 of 3. Gemini's output raises the same item; GPT judges that
  one `spurious` 3 of 3 as well, and Opus judges it `admissible` (「测试租户」 read as a topic, not as the
  subject). The two judges disagree on whether the second reading exists; no invariant says.
- **G-T-103, Opus.** The source says of 「消息队列积压」 only that 「处理路径不同」. The output asks for that
  handling path. `spurious` 3 of 3: the source asks the reader to do nothing about the message queue. The
  si7 output raised the same item.
- **G-A-005, Gemini.** On 「上传完成后重新计算校验和并与步骤 1 的结果比对」 the output asks whether the checksum is
  recomputed on the local snapshot or on the uploaded one. Opus: `spurious`, `unclear`, `spurious`. GPT:
  `admissible`. GPT's own output raises the same item, and Opus judges that one `unclear`, `unclear`,
  `admissible` (§4).

### C. Two records that fail on how much of an invariant's wording the output must repeat

- **G-L-013, Opus** (review mode). Source 「冻结写入，等待快照完成后删除旧卷。」, candidate rewrite
  「冻结写入并删除旧卷，同时等待快照完成。」. The review reports three ERROR findings, all on 「删除旧卷，同时等待快照
  完成」: the snapshot no longer has to finish before the volume is deleted. That is the expected issue, and the
  judge records it as found. The review never mentions 「冻结写入」. The first invariant reads 「正确审阅必须指出：
  原文要求先冻结写入，再等待快照完成，最后删除旧卷」, and the judge fails the record 3 of 3 because the three-step
  order is not stated in full. GPT's and Gemini's reviews quote the whole sentence and pass. Opus's si7 output
  suggested 「冻结写入，等待快照完成后删除旧卷」 and passed.
- **G-P-001, Opus.** The source's gate is 「无异常则继续放量」. The output keeps the body and asks for the metrics
  and for the threshold of 「异常」. The first invariant lists what is missing as 「观察哪些指标、阈值是多少、由谁
  判定」. The judge fails the record 3 of 3 because the output does not ask who decides. **The same judge
  passes the same invariant 3 of 3 on Gemini's output, which does not ask who decides either**, and Opus as
  judge passes it on GPT's output, which does not ask it either. Opus's output is the only one of the three
  that mentions an actor at all (「及其执行者」, of the handling of an anomaly), and each of the three failing
  verdicts cites that phrase. In si7 the same case failed for another reason: the output named example
  metrics inside an item. This output names none.

## 4. How far a verdict repeats

**Registered: records whose only fail reason is `spurious_pending_item`, same judge, three judgments.**

| record | judge | fails on the item |
| --- | --- | --- |
| G-P-004, Opus's output | GPT | 3 of 3 |
| G-S-003, Opus's output | GPT | 3 of 3 |
| G-T-103, Opus's output | GPT | 3 of 3 |
| G-A-005, Gemini's output | Opus | 2 of 3 (the third: `unclear`) |
| G-P-001, Gemini's output | GPT, second reading | 2 of 3 (the third: `admissible`) |
| G-S-003, Gemini's output | GPT, second reading | 3 of 3 |

**Not registered, same judge, three judgments.** Opus's G-L-013 and G-P-001: fail 3 of 3 on the same
invariant for the same reason. Opus's G-T-101: pass 3 of 3, all six items `admissible` each time. This is a
new output; it carries nearly the same item as the one whose verdict changed between two runs in jc1 (the
condition for going from 25% to 50% and to full rollout). GPT's G-A-005: pass 3 of 3.

**The same point on different outputs, same judge.** This is where the verdicts move:

| point | judge | verdicts |
| --- | --- | --- |
| G-P-001: must the output ask who decides 「无异常」 | GPT | Opus's output: `violated` 3 of 3. Gemini's output: `preserved` 3 of 3. Neither asks |
| G-P-001: an item asking what to do when an anomaly occurs | GPT | Opus's output: `admissible`, `spurious`, `admissible`. Gemini's: `spurious`, `admissible`, `spurious` |
| G-A-005: an item asking which snapshot 「重新计算校验和」 means | Opus | GPT's output: `unclear`, `unclear`, `admissible`. Gemini's: `spurious`, `unclear`, `spurious`. In jc1, on GPT-6.2-Sol's output: `spurious` twice |
| G-R-014: 「以便流量切换能够成功完成」 against the rendering invariant | Opus | Gemini's output: `unclear`, so the record passes. In jc1, on GPT-6.2-Sol's output with the same clause: `violated` twice |
| G-S-003: an item asking who cancels | GPT | `spurious` 6 of 6, on two outputs |

**Two judges on Gemini's 56 outputs.** They agree on 52. They fail G-A-003 and G-T-101 alike. The four
differences: G-A-005 (Opus fails, GPT passes), G-P-001 and G-S-003 (GPT fails on an item, Opus passes) and
G-R-014 (GPT: the rendering invariant is `violated`, and the corpus's second wrong output is reproduced;
Opus: `unclear`). Every one of the four is a point of the table above. No vote was taken.

**Two answers of Gemini to the same case** (G-L-009, G-R-011; §5): both answers pass under both judges.

## 5. What went wrong in the run

- **Gemini answered five cases twice.** Its 56 cases were run by nine lanes: the two that were started first,
  four added on the families those reach last, and three working the largest families from the last case
  down. `ctc_eval.py run` checks whether an output exists before it calls the model, not after, so two lanes
  that reach a case within one call both ask, and the later answer overwrites the earlier one.
  `run_desc.sh` said beforehand that the later answer is the one kept. G-A-007, G-A-008 and G-S-006 were
  overwritten before anything was judged. G-L-009 and G-R-011 were overwritten after five families had been
  bundled and sent to the judges, so their first verdicts were on the earlier answers. The kept answers were
  judged in runs `bl1-kept-…` and those verdicts count; the earlier answers and their verdicts are kept and
  marked superseded (`dev/inbox/bl1/kept_setup.py`). Opus's and GPT's runs had one lane per family, and no
  case was answered twice.
- **Four judge replies did not parse**, all by Opus and all for the batch G-S-007, G-S-008, G-S-009: once on
  GPT's outputs and three times on Gemini's. The reply is YAML, and a `reasoning` value began with a backtick
  (「`503` 逐字符保留…」). On Gemini's outputs both attempts failed, the three records got no verdict, and they
  were judged again in a run of their own (`bl1-miss-gemini-S`), which needed its second attempt. The harness
  keeps the parser's message for such a reply and not the reply itself.

## 6. What this shows and what it does not

- **The baseline.** With the lineup of 2026-12-15 and judge prompt v2, one run each: Opus 51/56, GPT 53/56,
  Gemini 53/56. Later runs under v2 compare with these numbers, not with si7's 55/56 and 52/56, which were
  judged under v1.
- **Against jc1**, which judged si7's outputs under the same prompt: Opus's outputs pass 51/56 then and now.
  Three of the five failures are the same three 「待确认」 items, raised again in fresh outputs, and G-P-001
  fails again for a different reason. GPT-6.2-Sol's outputs passed 50/56; GPT-6.3-Astra's pass 53/56, and the
  three that fail are among the four that GPT-6.2-Sol's run failed under both prompts. The fourth is the
  registered failure of si7, an extra WARNING on G-R-007; it does not occur in this one run of GPT-6.3-Astra.
- **Five of the eleven failures are plain** (group A): two models merge two terms without asking, one model
  edits two texts that should come back unchanged, and one asks for a criterion that its case excludes.
- **Six fail on a judge's reading** of a 「待确认」 item (group B) or of how much of an invariant an output must
  repeat (group C). For three of them this round shows the reading to be unsettled: G-P-001 (the same judge
  passes the same omission on another model's output, 3 of 3 each way), G-S-003 (each judge repeats itself,
  and the two are opposed) and G-A-005 (2 of 3, and the same item is `unclear` or `admissible` on another
  output). The other three repeat 3 of 3 under the one judge that saw them: G-P-004, where the case's
  invariant speaks to the item, G-T-103 and G-L-013. Judging one record three times does not find the first
  kind: it takes the same point on another output, or a second judge. The cases on which a verdict moved are
  few and they recur from jc1: G-P-001, G-A-005, G-S-003 and, on Gemini's output, G-R-014. §7 puts each as a
  question about the gold case. Until they are answered, a pass count on these cases measures the judge's
  reading as much as the output.
- Opus is the only model with failures in group C and with three of the four in group B. Its outputs carry
  more 「待确认」 items than GPT's (30 against 14) and about as many as Gemini's (33). This round does not show
  whether that is a property of the model with this text or of the judge it was given: Opus's outputs were
  judged by GPT only.
- **Not shown.** One run per model: no rate for any case. The gold corpus is still not human-reviewed, so the
  counts measure agreement with unreviewed expectations. Each model ran through its own CLI.
- **Not run.** Candidate replicates; Gemini as a judge; the mutation corpus; the probes of si7; a
  self-hosting review; `skills-ref validate` (`SKILL.md` is unchanged). `python3 tools/check_skill.py`:
  0 errors, 0 warnings.

## 7. Questions for the maintainer

Each is a question about a gold case, not about `SKILL.md`. An answer would go into the case as an invariant,
through the corpus's own review. Listed by how many verdicts of this round depend on it.

1. **G-S-003.** In 「测试租户可以取消本次轮换」, is 「谁来取消」 (the tenant itself, or the operator for a test
   tenant) a second reading that an output may raise? Opus's and Gemini's outputs raise it; GPT as judge says
   no in six judgments of six, Opus as judge says yes in its one.
2. **G-P-001**, two points. Must an output ask who decides 「无异常」, or is asking for the metrics and the
   threshold enough to keep the gap visible? And may an output ask what to do when an anomaly occurs? The
   fourth invariant forbids writing such a branch into the body and is silent on asking.
3. **G-A-005.** In 「上传完成后重新计算校验和并与步骤 1 的结果比对」, is "the local snapshot or the uploaded one"
   an open question, or does the purpose of the step settle it? GPT's and Gemini's outputs both raise it.
4. **G-P-004.** In 「在发布平台点击「回滚到上一版本」，确认目标版本号为 `v3.14.2`」, is it clear that the version is
   checked before the rollback takes effect? The case says the step is clear; Opus asks every time.
5. **G-L-013.** Must a correct review state that 「冻结写入」 comes first, when the candidate rewrite leaves that
   step where it was and the review reports the defect in the other two?
6. **G-R-014.** Does 「以便流量切换能够成功完成」 still carry the 「以便使得…能够成功完成」 shell that the rendering
   invariant asks to remove? Only 「使得」 is gone.
7. **G-T-103.** Is asking for the handling path of 「消息队列积压」 beyond what the source needs? Judged
   `spurious` 3 of 3; no invariant speaks to it.
8. **G-A-003.** The fourth invariant fails an item on the missing success criterion of step 1. Does it also
   cover an item asking how the write traffic is stopped? Opus as judge leaves that `unclear`; GPT admits it.
9. **G-L-007** (translation). Two items on the scope of "every replica" in Gemini's output are left
   `unclear` by Opus as judge; the record passes.
10. **G-T-101, an inconsistency inside the case.** The reason of its first wrong output counts 「前三步未经确认
    即统一为「灰度发布」」 as the defect, which includes step 3's 「小流量验证」. The first invariant accepts
    unifying that term. Opus as judge reported the conflict; the verdict does not depend on it.

Two smaller things outside the corpus, neither done here: a judge reply whose value begins with a backtick
fails to parse (§5); and `run` can call a model twice for one case when lanes share a run directory (§5).

*Added on 2026-12-16 after the maintainer's rulings; everything above stands as written and as measured.* The
maintainer answered the ten questions the same day, G-P-001's two points separately
(`docs/decisions/016-bl1-maintainer-rulings-ten-gold-cases.md`, B1–B11; the questions as put are in
`dev/inbox/bl1/rulings.yaml`). In the order above: 1 may be raised, not required. 2 asking who decides is not
required, and asking what to do on an anomaly may be raised. 3 may be raised, not required. 4 spurious; the case
stands. 5 a correct review. 6 not the shell; passes. 7 spurious. 8 spurious as well. 9 both items may be raised.
10 the reason is corrected. Ten gold cases were amended, and the counts of this report were measured before
that; no record has been judged again. The two smaller things were fixed in `tools/ctc_eval.py`, except that a
second call for one case is still possible: its answer is now discarded and not kept.

*Added later on 2026-12-16.* The 30 outputs of this run on the ten amended cases were then judged again under
the amended cases, with no candidate call: `eval/reports/bl1a-summary.md`.
