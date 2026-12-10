# si7 — adjudication of the reviews

Rulings by the orchestrator (Claude Fable 5.2) under the maintainer's delegation of 2026-12-10
(「你自行判断就好」). None is a maintainer ruling. The reviewers did not see each other's output.

| file | reviewer | role | input |
| --- | --- | --- | --- |
| `pq-gpt.yaml` | GPT-6.2-Sol, xhigh | formalizer | 18 items, the accepted text, 5 product questions; no run result |
| `pq-gemini.yaml` | Gemini 4 Neon, high | Chinese reader | the same 18 items; no accepted text, no run result |
| `pq2-gemini.yaml` | Gemini 4 Neon, high | Chinese reader | 5 more items, after the v2 and v3 runs |
| `adversarial-v4.yaml` | GPT-6.2-Sol, xhigh | adversarial reviewer | §5 of base and v4, the decisions, the probes with baseline counts |
| `naturalness-v4.yaml` | Gemini 4 Neon, high | naturalness and over-control | §5 of base and v4 only |
| `decode-v4.yaml` | GPT-6.2-Sol, xhigh | cold decoder | the whole v4 text and nothing else |
| `decode-v6.yaml` | GPT-6.2-Sol, xhigh | cold decoder | the whole v6 text and nothing else |

The adversarial and naturalness reviews are of v4. v5 and v6 answer them and were not reviewed in turn; the
cold decode was repeated on v6 (§5).

## 1. The product questions

`probes/resolutions.yaml` has the decisions (O1–O8) and the four questions left for the maintainer (Q1–Q4).
Where the two reviewers agree the orchestrator decided; where they disagree it did not.

| question | formalizer | Chinese reader | ruling |
| --- | --- | --- | --- |
| PQ1 scope of the "describes system behaviour" exemption | the decisions require "missing criterion or threshold only"; the text as written says more | S04, S12, S14, S16 are real ambiguities | O1: missing criterion or threshold only |
| PQ2 「并」 against 「，随后」 | M8 names both, so S06 is treated as S04 | S06 and T04: no second reading | not decided (O5, Q1); the candidate makes 「并」 a default |
| PQ3 a person as the other party | undetermined for S08 | S08 real; T03 (a feature's own flow) weak | not decided (O6, Q2); the candidate makes "a notified person in a feature's automatic flow" a default |
| PQ4 standard mode | undetermined | S15 real, S11 weak | not decided (O7, Q3) |
| PQ5 a continuous quantity | CTC-L004's test is met at exactly 80% | S16 real | O2: raised |
| imperative steps (S10) | raise, by M8's wording | none | O3: the registered expectation stands |
| 「自己本地的」 (T02) | — | none | O4: the registered expectation stands |
| a boundary inside a permission condition (T05) | — | weak; does not matter to the operator | O8: not raised |

## 2. The adversarial review of v4

**E1s — verdict `revise`.**

- *Restructure the fourth item of 「不算真歧义」 so that the item itself is limited to a missing criterion or
  threshold.* **Not taken.** v1b restructured the paragraph and raised the omitted object of a permission
  sentence once in three runs (ZA-01); the additive form does not, and it fixes BD-03 and gold G-L-010 on all
  three models. The review's reason stands as a limitation: the item is still listed under
  「不算真歧义」, and the cold decoder was asked about exactly that (§4 below).
- *Missed fire: with the two named readings read as a closed list, a grouping ambiguity in a system
  description goes unreported* (「收到故障通知并且节点离线或磁盘只读时…」). **Taken.** E1v writes
  「竞争读法（如动作由谁执行、是否包含边界值）」; the naturalness review raised the same point.
- *False fire: a boundary the counter can never reach* (「6 条以上」 where the count moves in fours).
  **Registered as BD-10.** It passes on base and on v5 on all three models, so no text answers it.
- *A permission condition's boundary is not covered by M2 or by PM-01's measurements.* **Agreed.** E1 names
  the system-behaviour case only (O8, Q4).

**E3d — verdict `revise`, classified `new`.**

- *Each hard exclusion silences a real ambiguity once the source says both parties can act.* Five
  counterexamples. **Taken.** E3v turns the exclusions into defaults that 「来源或上下文另有说明」 overrides.
  Two counterexamples are registered verbatim: AC-20 (a person who may take over) and AC-21 (the sentence
  after a 「并」 predicate changes topic).
- *「承接它的后续句子也沿用这一主语」 extends 「并」 beyond the predicate.* **Taken.** The clause is removed;
  the naturalness review gave a second counterexample to it.
- *「都可能执行」 can be read as general capability.* **Taken.** E3v says 「在该场景下都说得通」.
- *Replace the exclusions with 「判断施事是否唯一时，可参考…」.* **Not taken as worded.** v2 and v3 had no firm
  exclusion and raised AC-15 and AC-13 in every run on Opus 5.5; "may consider" is weaker still. The defaults
  keep v4's behaviour on those two and give way to the source, which is what the counterexamples need.
- *The paragraph can bypass §3's thresholds by declaring two readings unconditionally.* **Partly taken.**
  E3v routes to CTC-A005, whose trigger carries the threshold, and does not restate §3. AC-11 (standard mode)
  stays measure-only (Q3).
- *This is new normative content, not a clarification.* **Agreed.** It is admitted through `000-design.md` §20
  with gold G-A-001 as the failing input; the summary lists the six items.
- *012 M8 names 「并」 and the candidate implements only 「随后」.* **Recorded as Q1.**

## 3. The naturalness review of v4

**E1s — 3 of 5.** Every wording point is taken in E1v, which is close to the reviewer's own equivalent rewording:
the nominalised 「免除的只是…的提出与报告」, 「其中」 two steps from its antecedent, 「包含在内存在」,
「提出与报告」 beside the previous sentence's 「提出或报告」. The open-or-closed list is answered with 「如」.

**E3d — 2 of 5.** Taken in E3v:

- 「执行者」 for 「施事」, the term the rest of the skill uses for the rule;
- the verb list no longer hangs on 「另一个系统组件」; the handed-over things end in 「等」;
- 「后一个动作」 is written out where 「这个动作」 pointed back at the first one; 「原主语」, which had no
  antecedent, becomes 「原执行者」;
- 「下列情形施事可以确定」 used 「可以」 for ability; the sentence is rewritten without it;
- 「承接它的后续句子」, with its unclear 「它」, is gone with the clause.

Its over-control examples: AC-22 (a scheduler that goes on listening) is registered verbatim; the
「并」-then-handoff example is answered by removing the follow-on clause; the closed verb list is answered
by 「等」.

Not taken: nothing. One point is only partly met — the first sentence of E3v is still long (three
conditions before 「时」).

## 4. The cold decode of v4

The decoder read the v4 text alone. Its answers match the intent on every probe:

- 1(a), 1(i), 1(j): an item on who rebuilds the index; 1(b), 1(c) (「并」), 1(f) (own object), 1(g)
  (imperative), 1(h) (a log as recipient): none; 2: CTC-A005, ERROR in review.
- 3(a), 3(b), 3(c): an item on the boundary; 3(d) (「及以上」), 3(f) (a vague threshold in a system
  description), 3(g) (「超过」): none.
- 4: a text that describes system behaviour, lacks a threshold and has an actor ambiguity keeps its wording,
  is not asked for the threshold and is asked for the actor.
- 5: four items under 「不算真歧义」; the sentence after them limits the fourth; no contradiction.

Forks it reported:

- 1(d), a feature that notifies a person and then acts: resolved as no item.
- 1(e), a script that notifies a person and then renews a certificate: an item. This is AC-06's shape (Q2).
- 3(e), a boundary inside a permission condition: resolved as no item (Q4).
- 2: a lone sentence does not say what kind of document it is, so the review threshold is conditional.

**Limit.** This decode is of v4. E3v and E3w changed the paragraph it decoded; §5 is the decode of v6.

## 5. The cold decode of v6

The same probes, read against the v6 text alone. The answers match the intent on all but two:

- 1(a), 1(e), 1(i), 1(j): an item; 1(b) (「并」), 1(d) (a notified person in a feature's flow), 1(g)
  (imperative), 1(h): none; 2: CTC-A005, ERROR.
- 3(a), 3(b), 3(c): an item, by CTC-L004's referral; 3(d), 3(f), 3(g): none.
- 4 and 5 as for v4: no contradiction between the fourth item of 「不算真歧义」 and the sentence that limits it.

Forks:

- **1(f), 「…随后删除自己的暂存目录」: an item.** The decoder reads 「自己的」 as following whoever acts, so the
  default for "the original actor's own object" needs independent evidence of ownership. The Chinese reader
  read the same construction as unambiguous (T02), and no model raises AC-13 or AC-18 on v6. **Recorded as open
  item 37; no text change.**
- **1(c), the sentence after a 「并」 predicate: a separate item on who rolls back.** This follows from removing
  the clause both v4 reviews objected to. AC-19 passes on every model. **Recorded as open item 38.**
- **1(e), a script that notifies a person and then acts: an item.** AC-06's shape (Q2).
- **3(e), a boundary inside a permission condition: an item unless §5's conditions are confirmed.** v4's decode
  read it as no item; naming 「N 以上」 in CTC-L004 moved the reading. No model raises PM-01 on v6 (Q4).
