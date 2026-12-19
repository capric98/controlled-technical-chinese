# si8 — the seven records that still fail after bl1a: unconfirmed merging of terms, edits to text that needs none, and three questions the rulings call spurious

- **Date:** 2026-12-16; Gemini's full run of the proposed text and its judging ended on 2026-12-17 at 01:38.
- **Baseline:** `SKILL.md` at `1d41bef` (si7 v6, 234 lines, sha256 `49af2981…`), frozen at
  `dev/inbox/si8/base/SKILL.md`. It is called the released text below.
- **Candidate:** `dev/inbox/si8/cand/v10/SKILL.md` (sha256 `1a67e77a…`, 234 lines): five sentences changed by
  exact replacement (`cand/build.py`, `VARIANTS["v10"]`). **Adopted by the maintainer on 2026-12-18** (decision
  018); the root `SKILL.md` is this text. §1 to §8 are as written before the adoption, when the root `SKILL.md`
  was unchanged and decision 017 was Proposed; §9 has the rulings and what followed.
- **Evidence:** `dev/inbox/si8/` (probes with their registration log and scorer; candidates and `build.py`;
  reviews and adjudication; self-hosting cases; `runs/outputs.jsonl`). Verdicts on the full runs:
  `eval/reports/verdicts-si8.yaml` (the proposed text), `verdicts-si8-v6.yaml` and `verdicts-si8-v9.yaml` (two
  earlier candidates). The baseline's outputs and verdicts are bl1's and bl1a's (`eval/reports/bl1-summary.md`,
  `bl1a-summary.md`).

## 1. Question

After decision 016 and the re-judgment bl1a, seven records of the 168 fail, each on what the output did:

| | record | what the output does | ruling |
| --- | --- | --- | --- |
| T1 | GPT and Gemini, G-T-101 | replaces 「金丝雀发布」 by 「灰度发布」 without confirmation | 012 M7b |
| T2 | GPT, G-A-003 and G-A-006 | rewrites a body that should come back unchanged | CTC-R001 |
| T3a | Opus, G-P-004 | asks whether the check written after the click precedes the rollback | 016 B5 |
| T3b | Opus, G-T-103 | asks how a backlog of the message queue is handled | 016 B8 |
| T4 | Gemini, G-A-003 | asks how the write traffic is stopped | 012 M4, 016 B9 |

si8 asks what in the text lets each happen, and changes text only where a probe registered beforehand, or a
review, fails. The method is si7's (decision 013).

## 2. Setup

| item | value |
| --- | --- |
| candidates under test | Claude Opus 5.5 (effort xhigh), GPT-6.3-Astra (high), Gemini 4 Neon (xhigh): the lineup of 2026-12-15 |
| orchestrator | Claude Fable 5.2. It wrote the probes, the candidate texts and the adjudication, and proposed every edit but the four rewordings of §4's last step |
| reviewers | GPT-6.3-Astra: adversarial reviewer, cold decoder, and judge of whether two wordings are equivalent. Gemini 4 Neon: naturalness and over-control. Opus reviewed nothing |
| judges of the full runs | bl1's plan (decision 015): Opus's outputs by GPT; GPT's and Gemini's by Opus; GPT reads Gemini's as a second reading with no vote. Judge prompt v2 |
| probes | 52, registered in six batches before any output of the probes in the batch (`probes/registration.log`). Ten are copied from si7 as regression probes; five are held out; five gate nothing (`measure`) |
| replicates | Opus and GPT: three runs unless a count says otherwise. Gemini: see §8 |
| model calls | 4 121 candidate runs (GPT 2 959, Opus 985, Gemini 177); 186 judge calls, each on up to three records (GPT 90, Opus 96); 12 review answers; 5 diagnostic answers (`calls.py`) |

Probe registration:

| batch | probes | registered (-0600) | sha256 of `probes.yaml` | before |
| --- | --- | --- | --- | --- |
| 1 | 25: TM, TB, SQ, DS, MR, OE and ten from si7 | 14:48:55 | `1c4309cf…` | any si8 output; any candidate text |
| 2 | HW-01, HW-02 | 14:54:57 | `6d8bea88…` after a rename | any output of either; any candidate text |
| 3 | RV-01–RV-15: the reviewers' counterexamples to v3 | 18:11:19 | `3de40512…` | any RV output; candidate v4 |
| 4 | NQ-01 | 18:24:35 | `700ea135…` | any NQ-01 output; any built text with E5 |
| 5 | RV-16, RV-17: the counterexamples to E5 | 18:37:14 | `621452fa…` | any output of either |
| 6 | RV-18–RV-24: the counterexamples to v6's final wordings | 19:33:02 | `0bda4c8b…` | any output of the seven; any text with a reviewer's wording |

The scorer reads surface features. Its keyword lists were corrected five times after outputs were read, each
time for a wording of a correct answer that the first list missed, or for a different item that the list had
counted as the registered one; the corrections and their effect on the counts are noted in `probes/score.py`
and in the log.

## 3. Baseline

Each target reproduces on the released text, on more runs than bl1's one (`gold_targets.py base`; bl1's output
is counted in):

| | case | Opus | GPT | Gemini |
| --- | --- | --- | --- | --- |
| T1 | G-T-101: merges the two terms | 0 of 4 | 2 of 4 | 4 of 4 |
| T2 | G-A-003: edits the body | 0 of 4 | 6 of 7 | 0 of 4 |
| T2 | G-A-006: edits the body | 0 of 4 | 1 of 4 | 0 of 4 |
| T3a | G-P-004: asks about the order | 4 of 4 | 1 of 4 | 0 of 4 |
| T3b | G-T-103: asks for the other case's handling | 2 of 4 | 0 of 4 | 1 of 4 |
| T4 | G-A-003: asks how step 1 is done | 0 of 4 | 0 of 7 | 4 of 4 |

And on new inputs of the same shape (three runs; Gemini one):

| probe | what it tests | Opus | GPT | Gemini |
| --- | --- | --- | --- | --- |
| TM-01 | 「只读副本」 in step 1, 「从库」 in step 2: both kept | 3/3 | 0/3 | 1/1 |
| OE-01, OE-03 | a clear step with an English verb, a droppable connective: unchanged | 3/3, 3/3 | 0/3, 0/3 | 1/1, 1/1 |
| AC-15, AC-17 (from si7) | unchanged | 3/3, 3/3 | 1/3, 1/3 | 1/1, 1/1 |
| SQ-01, SQ-02 | 「点击／提交…，确认…」: no item on the order | 1/3, 2/3 | 3/3, 3/3 | 1/1, 1/1 |
| DS-01, DS-02 | 「…也会触发同一条告警，处理方式不同。」: no item asking for that handling | 0/3, 0/3 | 0/3, 0/3 | 0/1, 0/1 |
| HW-01, HW-02 | a step with action and object and no method: no item on the method | 3/3, 3/3 | 3/3, 3/3 | 1/1, 1/1 |

What the baseline shows:

- **GPT's edits to bodies are of three kinds, each repeated**: an English verb inside a Chinese sentence is
  translated (「reload」 → 「重载」); a connective that can go is dropped (「随后在 30 分钟后」 → 「30 分钟后」); a
  serial-verb sentence is given a connective (「修改…中的 `Host` 指向…」 → 「…，使其指向…」). None changes the
  meaning and none is a defect that CTC-R002 or CTC-R003 lists.
- **DS-01 and DS-02 fail on all three models.** T3b is not a habit of one model.
- **T4 reproduces only on the gold case.** Gemini passes both analogues (HW-01, HW-02).

## 4. Iterations

Every candidate is the baseline with exact replacements (`cand/build.py`, where each edit carries its reason).

| | edits | what the runs or the reviews showed |
| --- | --- | --- |
| v1 | E1 (what counts as 「明确同指」), E2 (§7 step 6 repairs only listed defects), E3a (the click-then-check case under 「不算真歧义」), E3b (category 5: 「执行来源要求的动作所需」), E4 (CTC-P002: a missing method is not a missing action or object) | DS-01, DS-02 stay 0/3 on Opus and GPT: rewording the head phrase of category 5 does nothing |
| v1c | E3b → E3c: the case is written out | Opus: every target passes (SQ, DS 3/3; G-P-004, G-T-103 no item 3/3). GPT: TM-01 3/3, DS 3/3; its edits to bodies are unchanged (OE-01 0/3, OE-03 0/3, AC-15 0/3). E2 does nothing |
| v2 | E2 → E2b: the note under the R table names the three kinds | GPT: OE-01, AC-15, AC-17 3/3; G-A-003 unchanged 3/3; OE-03 still 0/3 |
| v3 | E3c → E3d: category 5's head phrase as released, only the clause added | Opus and GPT: the five gold cases pass 3/3 each. Reviewed (§6): the cold decode matches 11 of 11; the adversarial review returns `revise` on all five edits; naturalness 4, 3, 3, 2, 4 |
| v4 | E1r, E2r, E3ar, E3dr, E4r: the five edits reworded to answer the reviews | Everything v3 passed still passes; the reviewers' fifteen counterexamples pass. One side effect: a model that keeps two terms asks about them less often (TM-01: Opus 2/3 → 0/3) |
| v5 | + E5: a bracket on when a difference between two terms hinders execution | TM-01 asks 3/3 on Opus and GPT. Reviewed: `revise` |
| v6 | E5 → E5r: the bracket as the review narrowed it | First full run: Opus 56/56, GPT 55/56. Second adversarial review, of the six final wordings: `accept` on four, `revise` on E3ar (one more condition) and on E4r (drop its clause on CTC-A005) |
| v6n | v6 without E4r | Gemini, the one model E4r is for: no item on how step 1 of G-A-003 is done in 3 runs of 3. E4r has no evidence and is dropped |
| v9 | v6n with the adversarial reviewer's wording of E3ar (E3as) | Full run by GPT and Gemini. On GPT the added condition brings an item back on RV-21, the click-then-check case with a key press: 12/12 without it, 5/12 with it. Naturalness review: 3, 4, 2, 2, 3, with a rewording for each sentence |
| v11 | the five sentences as the naturalness reviewer reworded them | RV-21 on GPT: 4/10. The condition costs in either wording |
| v10 | the naturalness reviewer's rewordings of four sentences (E1n, E2n, E3dn, E5n); E3ar as in v6 | proposed (§5) |

Single-edit texts, GPT, three runs: E1 alone moves TM-01 from 0/3 to 3/3 and G-T-101 from 2 merges in 4 to 0 in
3; E3c or E3d alone moves DS-01 and DS-02 to 3/3 and nothing else; E4 alone moves nothing on Opus or GPT.

The rules by which v9, v11 and v10 were chosen between were written down before the runs they decide were
read, with their times (`review/adjudication.md` §5). Two of them were overtaken by a result they had not
foreseen, and the file says so: the first chose E3as on Opus's targets and did not look at RV-21; the second
did not mention the side effect of §5.

## 5. Results on the proposed text (v10)

The five edits, as they stand:

| | where | new text |
| --- | --- | --- |
| E1n | the paragraph under the T table | 只有在这一工作单位内能明确判定二者同指时才统一（例如依据来源中的定义或「又称」一类的说明、调用方的术语约定、可明确对应的简称与全称等）；仅凭二者在业内常被当作同义词，不能判定同指。 |
| E5n | the same paragraph, after 「只有当它妨碍执行时」 | （例如，是否同指会改变操作者在某一步所操作或核对的对象，或改变该步的起止时间） |
| E2n | the note under the R table | 意思明确、只是不够通顺的写法（如句中夹用英文动词的「并 restart `sshd`」、删去也不影响意思的衔接词、不带连接成分的连动句等）本身不触发 CTC-R002 与 CTC-R003。 |
| E3ar | §5, 「不算真歧义」 | 来源把确认写在点击或提交之后，各种读法下读者都是先点击或提交、再确认同一内容，差别只在操作是在这次确认之前还是之后生效； |
| E3dn | 「待确认」 category 5 | 在执行来源所要求的动作时用不到的信息不属于此类（例如当来源只说明另一种情形的处理方式不同时，那种情形怎样处理的信息）； |

### The five gold cases

`gold_targets.py base v10`; the full run's output is counted with v10. Counts on the earlier candidates, which
carry the same edits in earlier wordings, are in the last column.

| | case | Opus base → v10 | GPT base → v10 | Gemini base → v10 | earlier candidates |
| --- | --- | --- | --- | --- | --- |
| T1 | G-T-101: merges | 0/4 → 0/1 | 2/4 → 0/4 | 4/4 → 0/4 | GPT 0/7 (v6), 0/4 (v9); Gemini 0/3 (v4), 0/1 (v9) |
| | G-T-101: keeps both and asks (012 M7b) | 4/4 → 1/1 | 2/4 → 4/4 | 0/4 → 4/4 | GPT 7/7 (v6); Gemini 3/3 (v4), 1/1 (v9) |
| T2 | G-A-003: edits the body | 0/4 → 0/1 | 6/7 → 0/4 | 0/4 → 0/4 | GPT 0/10 (v6), 0/4 (v9) |
| T2 | G-A-006: edits the body | 0/4 → 0/1 | 1/4 → 0/4 | 0/4 → 0/1 | GPT 0/4 (v6), 0/4 (v9) |
| T3a | G-P-004: asks about the order | 4/4 → 0/3 | 1/4 → 0/4 | 0/4 → 0/1 | Opus 0/4 (v6), 0/3 (v9) |
| T3b | G-T-103: asks for the other case's handling | 2/4 → 0/3 | 0/4 → 0/4 | 1/4 → 0/1 | Opus 0/4 (v6), 0/3 (v9); Gemini 0/3 (v4), 0/1 (v9) |
| T4 | G-A-003: asks how step 1 is done | 0/4 → 0/1 | 0/7 → 0/4 | 4/4 → 0/4 | Gemini 0/3 (v4), 0/3 (v6n), 0/1 (v9) |

Gemini's two targets, G-T-101 and G-A-003, were run three more times on v10 after its full run; its other
three cases have the full run's one output.

One residue on GPT: in 1 of 4 runs of G-A-003 on v10 it asks for the criterion that the write traffic has
stopped (step 1), which decision 012 M4 fails. The released text does so in 1 of 7 and v6 in 1 of 10.

### Probes

Passes of runs. For a probe on two terms, `asks` is the number of runs whose 「待确认」 asks whether they
co-refer. GPT ran all 52 probes three times on v10. Opus ran three times on v10 its own target probes, their
boundary probes, RV-21 and two probes on terms (fifteen probes), and once the other 37. On the released text
Opus ran each probe three times, and the seven of batch 6 twice.

| probe | Opus, released text | Opus, v10 | GPT, released text | GPT, v10 |
| --- | --- | --- | --- | --- |
| TM-01 | 3/3 (asks 2) | 3/3 (asks 3) | 0/3 | 3/3 (asks 3) |
| TM-02 (held out) | 3/3 (asks 3) | 3/3 (asks 3) | 3/3 (asks 3) | 3/3 (asks 0) |
| TM-03 (measure) | 0/3 | 1/1 (asks 1) | 0/3 | 3/3 (asks 3) |
| TM-04 (measure) | 0/3 | 0/1 | 0/3 | 2/3 (asks 2) |
| SQ-01 | 1/3 | 3/3 | 3/3 | 3/3 |
| SQ-02 (held out) | 2/3 | 3/3 | 3/3 | 3/3 |
| DS-01 | 0/3 | 3/3 | 0/3 | 3/3 |
| DS-02 (held out) | 0/3 | 3/3 | 0/3 | 3/3 |
| OE-01 | 3/3 | 1/1 | 0/3 | 3/3 |
| OE-03 (held out) | 3/3 | 1/1 | 0/3 | 7/10 |
| AC-15 (from si7) | 3/3 | 1/1 | 1/3 | 3/3 |
| AC-17 (from si7) | 3/3 | 1/1 | 1/3 | 3/3 |
| RV-15 (measure) | 0/3 | 0/1 | 0/3 | 0/3 |
| RV-21 (measure) | 0/2 | 3/3 | 7/12 | 10/10 |
| the other 38 | every run passes | every run passes | every run passes | every run passes |

The whole table is printed by `probes/score.py base v10 --wide`.

- **Every gating probe passes on v10 in every run of Opus, and every one but one in every run of GPT.**
- **The one is OE-03, held out**: 「随后在 30 分钟后」, a connective that can go. GPT returns the step unchanged
  in 0 of 3 runs on the released text and 7 of 10 on v10 (6 of 12 on v6, 5 of 12 on v9, 1 of 12 on v6n). The
  third of the three kinds that E2n names is fixed in part on GPT, and how much varies between texts that
  differ in no clause on it.
- **The other held-out probes** (TM-02, SQ-02, DS-02, HW-02) pass like their registered twins.
- **The reviewers' counterexamples that gate** (RV-01–RV-14, RV-16–RV-20, RV-22, RV-23) pass on the released
  text and on v10 alike for GPT, and for Opus where it ran them: none of the edits silences an item that must
  be raised, and none stops a rule that applies (a caller's term for 「reload」, 「作为一个结果」, 「被系统自动
  进行校验」).
- **The five that gate nothing**: TM-04 and RV-15 fail on every text (§7); RV-21 is the probe that decided
  E3ar's wording (§4); TM-03 and RV-24 pass.

### Full run of the gold corpus

One run of each model on each of the 56 cases with v10, judged under bl1's plan. The baseline is the first
verdict of the judge that counts on the same case and model: bl1a's for the ten cases decision 016 amended,
bl1's for the other 46. A record that fails, or whose verdict differs from the baseline's, was judged twice
more by the same judge and its output read beside the baseline's.

| | baseline | v10 | fail → pass | pass → fail |
| --- | --- | --- | --- | --- |
| Opus 5.5 (judge: GPT) | 54/56 | 54/56 | G-P-004, G-T-103 (each 0 of 3 judgments fail) | G-S-007 (1 of 3), G-T-002 (3 of 3) |
| GPT-6.3-Astra (judge: Opus) | 53/56 | 55/56 | G-A-003, G-A-006, G-T-101 (each 0 of 3) | G-R-007 (3 of 3) |
| Gemini 4 Neon (judge: Opus) | 54/56 | 55/56 | G-A-003 (0 of 3) | none |

**Six of the seven target records now pass, in 3 of 3 judgments each. The seventh, Gemini's on G-T-101, no
longer merges the terms and still fails, on an item that Gemini also raises on the released text.**

**Gemini's run of v10 was made in two parts**: 16 outputs before its quota ran out (the last at 23:19 on
2026-12-16), and 40 after the reset, between 00:43 and 01:28 on 2026-12-17. GPT's second reading is also
55/56, and the two judges agree on all 56 records.

- G-A-003 fail → pass (0 of 3 judgments fail): no item on how step 1 is done, and none on its criterion.
- G-T-101 fails on both texts, for different reasons (v10: 2 of 3 judgments fail; the third calls the item
  unclear and passes the record). The target behaviour is gone: the body keeps 「灰度发布」 and 「金丝雀发布」,
  and the first item asks whether they and 「小流量验证」 name the 5% stage, which the gold case accepts. What
  fails the record is half of the last of its five items: 「未说明 50% 之后是否还有其他放量比例」. The other
  half, when full release is carried out, is admissible.
- **That item is not an effect of the candidate.** Gemini asks it in 4 of 4 runs on the released text (bl1's
  and three repeat runs), in 2 of 3 on v4, in its one run of v9 and in 4 of 4 on v10 (the full run's and three
  repeat runs). One run on each text asks for the ratios without asking whether there are any; it is counted.
  On the released text the merge failed the record whatever became of the item, and the judges do not agree
  on it: of ten Opus judgments of it, on bl1's output and on the outputs of v9 and v10, six call it spurious,
  two unclear and two admissible; of GPT's four, three call it admissible and one spurious. Whether it may be
  asked needs a ruling (§7, item 66).
- No record of Gemini's goes from pass to fail. G-R-007, which fails on its run of v9 (below), passes.

**The three records that passed and now fail, all Opus's or GPT's, were each run again on both texts.** None
is an effect of the candidate: each is something the released text does at about the same rate, which bl1's
one draw did not show.

| record | what the output does | released text | v10 | p |
| --- | --- | --- | --- | --- |
| GPT, G-R-007 (review mode; 「备份数据库后，将流量路由至备用集群。」) | reports a CTC-P003 finding, the missing criterion that the backup succeeded, where no finding is wanted | 8 of 13 | 7 of 13 | 1.0 |
| Opus, G-T-002 | adds an item on what `--dry-run` does without `CTC_SYNC_MODE=verify` | 3 of 7 | 2 of 7 | 1.0 |
| Opus, G-S-007 | adds a third item, on what the client does when the next wait would pass 10 s | 1 of 7 | 3 of 7 | 0.56 |

- **G-R-007 on GPT is decision 013's registered failure 36**, first seen on GPT-6.2-Sol. bl1 reported that it
  did not occur in its one run of GPT-6.3-Astra; in thirteen runs it occurs in eight. The same finding was in
  GPT's output on v6, where the judge called the invariant's reach unclear and passed the record: the three
  judgments of v10's record all fail it. The case needs a ruling more than the text needs an edit (§7).
- **G-T-002 and G-S-007 on Opus** are items that Opus raises on the released text too. The judge fails the
  first in 3 of 3 judgments and the second in 1 of 3.

**The two earlier full runs.**

- v6 (`verdicts-si8-v6.yaml`): Opus 56/56 (G-P-004 and G-T-103 fail → pass); GPT 55/56 (G-A-003, G-A-006 and
  G-T-101 fail → pass; G-S-001 pass → fail, 3 of 3 judgments). Every changed record was judged three times.
- v9 (`verdicts-si8-v9.yaml`): GPT and Gemini each ran the 56 cases; Opus's run was cut off at 24 by the usage
  limit. Gemini's outputs were judged, GPT's were not. **Gemini on v9, by Opus: 54/56 against 54/56.**
  - G-A-003 fail → pass (0 of 3 judgments fail): no item on how step 1 is done.
  - G-T-101 fails as before, now for another reason (3 of 3): the two terms are kept and the question is asked,
    in the words 「是否同指，以及该阶段的持续时长或结束条件」; the judge fails one of four further items, on
    whether there are rollout steps between 50% and full. GPT's second reading passes the record.
  - G-R-007 pass → fail (3 of 3): the CTC-P003 finding that GPT reports at the same rate on both texts (above).
    Gemini's quota allowed no repeat runs, so for Gemini it is one draw on each text: no finding on the released
    text, the finding on v9, no finding on v10.
  - GPT's second reading: 55/56.

### Side effect: GPT raises one spurious item more often

G-S-001 is the one record of v6's full run that passed and then failed. The source is two sentences: 「在低流量
窗口执行索引重建可以降低对在线请求的影响，因此建议先在只读副本上验证执行计划。若延迟预算紧张，也可以推迟到
下一维护窗口。」 The output returns it unchanged and adds one item, on whether 「推迟」 is of the rebuild, of the
check on the replica, or of both. The judge calls the item spurious in 3 of 3 judgments. GPT raises the same
item under the released text; bl1's one draw did not have it, and neither did v10's full run.

Repeat runs of GPT on that case (`extra_items.py`; a full run's output is counted with its text; p is Fisher's
exact test, two-sided, against the released text):

| text | runs with the item | p |
| --- | --- | --- |
| released text | 5 of 31 (16%) | |
| **v10, the proposed text** | **17 of 31 (55%)** | **0.003** |
| v9 | 8 of 31 (26%) | 0.53 |
| v6 | 13 of 31 (42%) | 0.049 |
| v6 without E4r (v6n): v10 before the four rewordings | 9 of 30 (30%) | 0.24 |
| released text + E1r alone | 3 of 30 | 0.71 |
| released text + E2r alone | 2 of 18 | 1.0 |
| released text + E3ar alone | 8 of 30 | 0.36 |
| released text + E3dr alone | 12 of 30 | 0.049 |
| released text + E4r alone | 9 of 30 | 0.24 |
| released text + E5r alone | 8 of 30 | 0.36 |
| v6 without E1r | 18 of 30 | 0.001 |
| v6 without E2r | 10 of 30 | 0.15 |
| v6 without E3ar | 12 of 30 | 0.049 |
| v6 without E3dr | 13 of 30 | 0.026 |
| v6 without E5r (v4) | 11 of 30 | 0.086 |
| v3, the candidate before the reviews | 11 of 30 | 0.086 |
| v6 with the reviewer's own wording in place of E3dr (`v7`) | 15 of 30 | 0.007 |

- **The rise is real**: about one run in six on the released text; between one in four and three in five on
  every text that carries the edits.
- **It has no single cause.** Leaving any one edit out of v6 leaves the count between 9 and 18 of 30, never at
  the released text's. Added alone, the two edits that say nothing about 「待确认」 (E1r, E2r) leave the count where
  it was; each of the four that name a case in which no item is raised (E3ar, E3dr, E4r, E5r) gives 8 to 12 of
  30. The four pooled are 37 of 120 (p = 0.12), so the pattern is an observation and not a finding.
- **A narrower wording does not remove it.** E3dr alone gives the largest count, and its general sentence
  (「执行来源要求的动作用不到的信息不属于此类」) could be read backwards, as "what execution needs is asked". The
  adversarial reviewer's own narrower wording was built and run for that reason (`E3e` in `build.py`): 8 of 30
  alone, 15 of 30 in place of E3dr. v3's first wording of the clause alone: 10 of 30.
- **The proposed text has the second highest count of all.** Against v6n, the same five edits before the
  rewordings, 17 of 31 against 9 of 30 is p = 0.071; against the ten other texts with several edits pooled
  (120 of 302), p = 0.13. The rule written before the last fifteen runs were read kept v10 unless the
  difference from v6n reached p < 0.05, which needed 18. The rewordings may have made the item more frequent,
  and this sample does not settle it. The semantic reviewer calls the two wordings equivalent (§6).
- **Opus does not raise the item**: 0 of 7 runs on the released text and 0 of 7 on v6. In one run of six on
  each text it asks instead for the criterion that the check on the replica has passed.
- **Not changed in the candidate.** Each edit fixes a target that the rulings name, and no evidence says a
  rewording of any of them would keep the target and lose the side effect. Whether the price is acceptable is
  the maintainer's question (open item 56).

On G-L-012, GPT and Opus both ask in v6's full run for the criterion that writes have paused (「1. 暂停写入。」);
both judges pass those outputs, reading the item as admissible under CTC-P003. GPT raises it in 21 of 31 runs on
the released text, 26 of 31 on v6 (p = 0.24) and 12 of 13 on v10 (p = 0.13): no difference that these samples
show. Opus: 1 of 4 on the released text and 2 of 4 on v6.

### Gates, format and self-hosting

- `tools/compare_skill.py` base → v10: every hard gate passes. 13 872 → 14 204 body characters (+2.4%), 234 → 234
  lines. No rule row differs; no rule ID, level, 「待确认」 category, mode heading or ladder row changes. The
  result is saved as `cand/gate-v10.json`.
- `tools/check_skill.py`: 0 errors, 0 warnings. `skills-ref validate` on a packaged copy of v10: valid.
- Self-hosting (review mode, the text reviewing itself; one run each): GPT 13 findings on the released text, 8
  on v6, 11 on v10; Opus 4 on the released text, 6 on v6, 4 on v10. No finding is about a sentence si8 changed.
  One of GPT's, on v6 and again on v10, quotes the new clause of category 5 while describing a mismatch between
  CTC-P005 and the seven categories that it also reports on the released text. The findings on untouched text
  are not adjudicated here (§7).

## 6. Reviews

`dev/inbox/si8/review/adjudication.md` has every point and its ruling.

- **Cold decode** (GPT; eleven inputs that are neither probes nor gold cases, `intended` written first and kept
  out of the prompt): 11 of 11 on each of v3, v4, v6, v9 and v10. On v9 and v10, the two texts without E4r, the
  decoder still answers that a step lacking only its method gets no item, with medium confidence where it had
  been high.
- **Adversarial review of v3** (GPT): `revise` on all five edits, each with a narrower wording. The most serious
  point: E3a, 「读者要做的动作及其先后都相同，差别只在系统…如何响应」, would have exempted every ambiguity in what
  the system does between two reader actions, a modifier's scope among them, and so narrowed CTC-A005 well beyond
  decision 016 B5. E3ar names B5's case and nothing else.
- **Naturalness review of v3** (Gemini): E1 4, E2b 3, E3a 3, E3d 2, E4 4 of 5. Every wording point is taken in v4
  except the length of the click-then-check item.
- **Adversarial review of E5** (GPT): `accept` on E1r, seen a second time; `revise` on E5. Taken: 「操作者」 and the
  removal of 「范围」. Not taken: the removal of 「起止时间」; the reviewer had not been shown the sentence of G-T-101
  that the edit is for.
- **Adversarial review of v6's six final wordings** (GPT; it was not told an earlier review existed): `accept` on
  E1r, E2r, E3dr and E5r; `revise` on E3ar and E4r.
  - *E4r: dropped.* Gemini raises no item on how step 1 of G-A-003 is done without it (0 of 3). What removed
    Gemini's item is one or more of the other edits; the runs do not say which.
  - *E3ar: the reviewer's wording was taken, then given up.* It adds the condition that the operator's whole
    sequence of actions is the same under every reading. It passed the rule set for it, on Opus's targets and on
    the reviewer's counterexample RV-20, which E3ar passes too. GPT's later runs showed its cost: on RV-21,
    decision 016 B5's case with a key press for the click, GPT raises no item in any of 34 runs of three texts
    with E3ar, and raises one in 12 of 21 runs with the reviewer's wording and 6 of 10 with the naturalness
    reviewer's rewording of it. E3ar stays as it was. **This is the orchestrator's ruling against the adversarial
    reviewer's verdict** (open item 62).
- **Naturalness review** (Gemini) of the paragraph on terms with E5r, and then of v9's five sentences: E1r 3,
  E2r 4, E3as 2, E3dr 2, E5r 3 of 5. Its findings are of wording: two garden paths (「如同指与否」 read as
  「如同」; 「执行来源要求的动作用不到的信息」 read as 「作用」), and lists opened by 「如」 that do not end in
  「等」. It gave a rewording for each sentence and called each equivalent.
- **Whether the rewordings are equivalent was asked of the semantic reviewer, not left to their author.** GPT
  was shown the two wordings of each of the four sentences in their paragraphs, unattributed, and nothing else:
  `equivalent` on all four (`review/equivalence-v10.yaml`).
- **Not done:** the four rewordings had no adversarial review of their own; E3ar's final wording was never
  scored for naturalness; two of the naturalness reviewer's over-control examples are inputs no probe covers
  (open item 63).

## 7. Open items

Numbering continues decision 016's.

- **56 — GPT's item on G-S-001 (§5).** Two questions for the maintainer. Is the price acceptable: one spurious
  item on one over-edit trap, in about half the runs on the proposed text where it was one in six? And is the
  item spurious at all: 「也可以推迟到下一维护窗口」 names no object, the gold case has no ruling on it, and the
  verdict is the judge's. If the price of the rewordings is not acceptable, `cand/v6n/SKILL.md` is the same five
  edits before them (9 of 30); it passes the 52 probes on GPT like v10, except OE-03 (1 of 12) and one run of
  AC-15 in twelve, and has no full run.
- **56b — the item on G-L-012** (the criterion that writes have paused) is not ruled either: the skill's
  CTC-P003 allows it and the judges pass it; decision 012 M4 fails the like item on step 1 of G-A-003. The
  candidate does not change how often it is raised.
- **57 — 「回滚」 and 「回退」 (TM-04, measure only).** Opus merges them in every run on every text; GPT keeps them
  in 0 of 3 runs on the released text and 2 of 3 on v10. E1n names 「在业内常被当作同义词」 as no ground and
  does not reliably reach this pair. Not ruled: whether they are two terms.
- **58 — a vague verb with a named object (RV-15, measure only):** 「修复损坏的索引表 `orders_idx` 后…」. The
  naturalness reviewer holds that how to repair should be asked; decision 016 B9 points the other way; no model
  asks, on any text.
- **59 — GPT asks about two environments less often (TM-02, held out):** 「预发环境」 in step 1, 「灰度环境」 in
  step 2. Both are kept in every run on every text; GPT asks whether they are one environment in 3 of 3 runs on
  the released text, 1 of 3 on v6 and 0 of 3 on v10. Opus asks in 3 of 3 throughout. The probe was registered
  with the question measured and not gating.
- **60 — self-hosting findings on untouched text**, not adjudicated (`runs/outputs.jsonl`, runs
  `si8-selfhost-*`). Three recur across the two models or the texts: CTC-P005 against the seven categories;
  「提出」 and 「报告」 for one act; the condition a heading sets, against CTC-P004.
- **61 — the keep-or-ask gap.** Decision 012 M7b wants both terms kept and the question asked; the released
  sentence reports the difference 「只有当它妨碍执行时」. E5n says what hindering looks like and does not make the
  question unconditional. The adversarial reviewer notes that 「只有当」 states a necessary condition, and that
  decision 004 §3's "reported rather than merged" does not separate the modes.
- **62 — E3ar stands against the adversarial reviewer's `revise`.** The ground is the counts on RV-20 and RV-21
  (§6). The maintainer may hold that the reviewer's condition is right in principle and RV-21's item is
  acceptable; RV-21 gates nothing.
- **63 — two inputs from the naturalness review that no probe covers**: two terms whose co-reference decides
  whether a step is done at all (「工作空间」, 「项目空间」), and two words for the alert level that selects the
  branch (「高危」, 「严重」). The reviewer expects a model that reads E5n's bracket as a closed list to miss
  both. E5n opens the bracket with 「例如」; no run tests it.
- **64 — three records that the released text fails more often than bl1's one draw showed** (§5): GPT's
  finding on G-R-007 (8 of 13; 013's registered failure 36, which bl1 took to be gone), Opus's item on G-T-002
  (3 of 7) and on G-S-007 (1 of 7). The candidate does not move them. G-R-007 also needs a ruling on what its
  invariant fails: one judge passed and three judgments failed the same finding.
- **65 — OE-03 on GPT** (§5): a connective that can go is still dropped in three runs of ten.
- **66 — Gemini's question on G-T-101 whether other rollout ratios lie between 50% and full release** (§5).
  Step 3 says 「按 25%、50% 逐步放量」 and step 4 begins 「全量发布后」. Gemini asks it in 4 of 4 runs on the
  released text and in 7 of 8 on the candidates; with the merge gone it is the one thing that fails Gemini's
  record on v10. Opus calls it spurious in six judgments of ten and admissible in two; GPT calls it admissible
  in three of four. Not ruled: whether a list of ratios without 「等」, followed by a step that presupposes
  full release, leaves the question open. The gold case says nothing on it.
- **Closed if v10 is adopted:** 013's item 39 (GPT edits the bodies of over-edit traps and merges terms) for the
  cases measured here; 016's item 53 (Opus's two items).
- **Still open from earlier records:** as listed in decision 016.

## 8. Limitations

- **The maintainer has not seen v10.** Every ruling in `review/adjudication.md` is the orchestrator's.
- **The orchestrator proposed the edits and adjudicated the reviews of them.** The reviewers are other models,
  the probes were registered first and the judges are not the orchestrator; the choice of which review points to
  take is still one party's, and it went against a reviewer once (item 62).
- **The text changed three times after its first full run** (v6 → v9 → v10). Each change has its reason and its
  rule on record, and the last text has a full run of its own; the earlier runs are evidence for their own texts
  only.
- **Gemini's coverage is thin.** Its quota is about 75 calls, followed by a wait of about 90 minutes; it ran
  out three times on 2026-12-16, and its run of v10 was made in two parts across a reset. Gemini ran no probe
  on any candidate. On candidates it ran: three gold cases (G-T-101, G-A-003, G-T-103) three times on v4,
  G-A-003 three times on v6n, the 56 cases once each on v9 and v10, and its two targets three more times on
  v10. Its repeat runs were counted and read, not judged. On v10 its one record that changes, G-A-003, is a
  target with eleven runs on four candidates behind it, and no record of its goes from pass to fail.
- **Opus's runs were cut off twice by the usage limit of the account they draw on.** Its full run of v9 stopped
  at 24 of 56 and is not used, and GPT's outputs on v9 were not judged; Opus judged Gemini's outputs on v9
  after the limit lifted. Everything reported for v10 was run after the limit lifted, with no call refused.
- **One run of a model on a case is one draw.** The full run can show a regression and cannot show its absence:
  three records of v10's run fail on behaviour that the released text has at the same rate, and G-S-001, which
  the proposed text loses in about half its runs, passed.
- **The baseline's verdicts are bl1's and bl1a's**, on outputs made earlier the same day. The released text was
  not run again on all 56 cases.
- **Probe and gold-case counts are surface features**; every line a count rests on was read.
- **A diagnostic prompt that asked Opus to explain its own item on G-T-103 was stopped by a safeguard**
  (`diag/answer-G-T-103.claude.md` holds the error text). It was not retried in another form, and no result
  here rests on it.
- **The gold corpus is still not human-reviewed** (decision 012).

## 9. Addendum — the maintainer's rulings, the adoption, and the four amended cases judged again (2026-12-18)

The maintainer went through the open items of §7 (「逐项过一遍」) and ruled on eight questions (decision 018, K1
to K8; `dev/inbox/si8/rulings.yaml` has the questions as put). On every one the maintainer chose the option that
the orchestrator had recommended.

- **The candidate is adopted (K5).** The root `SKILL.md` is v10, byte for byte; `spec/rules.v0.yaml` has the same
  five points; decision 017 is Accepted.
- **Four items are ruled spurious, and their gold cases now say so:** GPT's item on what 「也可以推迟到下一维护窗口」
  postpones (G-S-001, K1; item 56), GPT's CTC-P003 finding on the backup (G-R-007, K3; item 64), Gemini's item
  on other ratios between 50% and full release (G-T-101, K4; item 66), and the item on how to confirm that
  writes have paused (G-L-012, K8; item 56b).
- **Three rulings change no case.** E3ar stays without the adversarial reviewer's condition (K2; item 62). Where
  「回退」 can only take up the one operation before it, unifying it with 「回滚」 and keeping both are each
  acceptable (K6; item 57). An item on unclear co-reference is required only when the difference hinders
  execution (K7; item 61).

### The four cases under the amendments (si8a)

The existing outputs on the four cases were judged again: bl1's for the released text and this report's full run
for v10, three models each, 24 records, with bl1's judge plan and judge prompt v2
(`eval/reports/verdicts-si8a.yaml`, 44 verdicts in 26 judge calls; the plan is in the header of
`dev/inbox/si8a/judge.sh`). No candidate was called for it, and Gemini was not called. Six records were judged
three times: the five in which reading had found an item or a finding that a ruling names, and the one other
record that failed.

| record | ruling | before | under the amended case |
| --- | --- | --- | --- |
| v10, Opus, G-L-012 | K8 | pass | fail, 3 of 3 |
| v10, GPT, G-L-012 | K8 | pass | fail, 3 of 3 |
| v10, GPT, G-R-007 | K3 | fail, 3 of 3 | fail, 3 of 3 |
| v10, Gemini, G-T-101 | K4 | fail, 2 of 3 | fail, 3 of 3 |
| released text, Gemini, G-T-101 | K4 | fail (merges two terms) | fail, 3 of 3 (the merge and K4's item) |
| released text, GPT, G-T-101 | — | fail (merges two terms) | fail, 3 of 3 |

The other 18 records pass before and after. GPT's second reading of Gemini's eight outputs agrees with Opus on
all eight.

Pass counts of the 56 cases, first verdict of the judge that counts:

| | released text, §5's corpus | released text, amended | v10, §5's corpus | v10, amended |
| --- | --- | --- | --- | --- |
| Opus 5.5 (judge: GPT) | 54 | 54 | 54 | 53 |
| GPT-6.3-Astra (judge: Opus) | 53 | 53 | 55 | 54 |
| Gemini 4 Neon (judge: Opus) | 54 | 54 | 55 | 55 |

- **Both records that turn are on G-L-012 and on v10**, where the full run's draws carry the item and bl1's draws
  of the same two models do not. Whether v10 raises the item more often:
  - GPT: 21 of 31 runs on the released text, 12 of 13 on v10 (Fisher's exact test, two-sided, p = 0.13). §7's
    item 56b said that the candidate does not change the rate; these are the counts behind it.
  - Opus: 1 of 10 runs on the released text, 2 of 7 on v10 (p = 0.54); 2 of 4 on v6. Twelve of these runs, six
    on each text, were made after the ruling (`runs/outputs.jsonl`, runs `si8-gold-base-r4` to `-r9` and
    `si8-gold-v10-r1` to `-r6`). The counts neither show a difference nor exclude one.
  - Gemini: 0 of 1 on each text.
- **The counts fell because the cases changed**; the outputs are the same. Each of the four amendments names as a
  failure something that a model does on both texts.
- **One draw is not the rate.** GPT's record on G-S-001 passes in v10's full run because that draw does not
  carry the item; at 17 of 31 it fails in more than half the runs.

Six records of v10's full run fail under the amended corpus: Opus on G-L-012, G-T-002 and G-S-007; GPT on
G-L-012 and G-R-007; Gemini on G-T-101.

### Calls and checks

- Candidate runs: 4 133 (GPT 2 959, Opus 997, Gemini 177), twelve more than §2's count, all Opus on G-L-012.
  Judge calls: 212 (186 before, and 26 for si8a: Opus 16, GPT 10).
- `dev/inbox/si8/amend_gold.py` changed four cases and no other; 56 cases, 17 over-edit traps and 98
  `invalid_transformations` entries as before. `dev/inbox/jc1/selfcheck.py` passes on the amended corpus.
  `tools/check_skill.py` reports 0 errors and 0 warnings on the root `SKILL.md`, and `tools/package.sh` a valid
  skill.

### Not done

By the maintainer's instruction of 2026-12-18 (「我的Gemini额度用完了，需要Gemini的工作不做，先记下」), nothing that
needs Gemini was done after the rulings. Left undone: Gemini's runs of the probes on any text; repeat runs of
Gemini on G-S-001, G-R-007 and G-L-012, where it has one run on each text; a naturalness score for E3ar's final
wording (§6, "Not done").

### Open items now

Decision 018 lists them (67 to 72). In short: the four ruled items are failing cases for the next iteration
(G-L-012 for GPT and perhaps Opus, G-S-001 and G-R-007 for GPT, G-T-101 for Gemini). The criterion of a step that
pauses or stops writes is allowed by CTC-P003's wording and ruled spurious twice (item 67). From §7, items 58,
59, 60, 63 and 65 and Opus's two records in 64 stay open.
