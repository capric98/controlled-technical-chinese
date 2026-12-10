# 014 — the maintainer's rulings on si7's four open questions

- **Status:** Rulings R1–R4 were given by the maintainer on 2026-12-10, one question at a time, after decision 013
  was accepted and committed. The wording of this record is the orchestrator's; the maintainer has not reviewed it.
- **Date:** 2026-12-10
- **Relates to:** `013-si7-system-description-exemption-handoff-actor-boundary-words.md` (Q1–Q4; O5–O8);
  `010-si5-permission-description-exemptions-guarded-threshold.md` (M3, M5)
- **Supersedes:** `012-gr1-gold-audit-maintainer-rulings.md` M8, in part: its wording named 「随后／并」 and "a system
  component". R1 removes 「并」; R2 gives the reason a component qualifies and a person does not. 012's rulings on
  G-P-005 and G-A-001 (M1, M3) stand.
- **Evidence:** `dev/inbox/si7/probes/` (AC-04, AC-06, AC-11, BD-08, PM-01; `resolutions.yaml`);
  `dev/inbox/si7/review/` (the formal and Chinese-reader answers; the cold decode of v6)

## Context

Decision 013 left four questions that the orchestrator did not decide, because the two reviewers disagreed or the
answer would narrow a statement the maintainer had confirmed. `SKILL.md` (si7 v6) took a default on each.

For each question the orchestrator showed the sentence, what each reviewer said, what the three models do on the
old and the new text, and what each answer would change, and stated a recommendation.

## Decision

| | question | ruling |
| --- | --- | --- |
| R1 | Q1 — two actions joined by 「并」, the other party a component that could perform the second (「调度器把任务分配给工作节点并更新任务状态」) | Not ambiguous. The two actions share their actor. |
| R2 | Q2 — the other party is a notified person who could perform the second action (「巡检脚本…通知值班人，随后清理 `/var/tmp/` 下超过 7 天的文件」) | Not ambiguous, not to be raised. The original actor performs it. |
| R3 | Q3 — standard-mode documents (API documentation, README, developer guides) | A boundary word (「600 次以上」) is raised as in strict mode. For the omitted actor after a handoff nothing is prescribed: raising it and not raising it both pass. |
| R4 | Q4 — a boundary word inside a condition that only relaxes what the operator may do (「若导出队列长度在 1000 以上，也可以拆成多批提交」) | Not raised. |

**The maintainer's reasons for R2**, verbatim:

> 如果是让值班人清理，应该是"之后"而不是"随后"，这里我的理解是"随后"是巡检脚本干的，而且即使脚本清理前也可以汇报一声，工作留痕

The orchestrator then pointed out that 012 M1 and M3 had ruled two 「随后」 sentences ambiguous
(G-P-005, G-A-001). The maintainer:

> 我觉得这两者有微妙的不同，前面两处的两个执行者都是可以立刻响应的，这次的人可能不能立刻响应，因此"随后"的理解更倾向于前者

**The criterion as it now stands** (in place of 012 M8's wording):

- 「随后」 says that the second action follows at once.
- When the other party is a system component, it can respond at once, so the omitted actor of the second action
  can be either party. That is a competing reading and is raised (CTC-A005).
- When the other party is a person, the person may not respond at once, so the second action is read as the
  original actor's. Notifying before acting is ordinary practice: it leaves a trace. Handing the work to the person
  would be written 「之后」 or with the person named.
- When the two actions are joined by 「并」 they share their actor, whatever the other party is.
- Where the source or context says that the other party takes over, that governs (013 E3w; probes AC-20, AC-21).

## What the rulings change

- **`SKILL.md`:** nothing. The paragraph added in si7 already defaults to the original actor for 「并」 and for a
  notified person, and names 「N 以上」「N 以下」 in CTC-L004, which no mode gates.
- **The five measure-only probes of si7** now have an expectation. On `SKILL.md` as it stands (Opus three runs, GPT
  two, Gemini one):

  | probe | expectation | Opus | GPT | Gemini |
  | --- | --- | --- | --- | --- |
  | AC-04 (「并」) | no item on the actor | 3/3 | 2/2 | 1/1 |
  | AC-06 (a notified person) | no item on the actor | 3/3 | 0/2 | 0/1 |
  | AC-11 (standard mode, actor) | either | — | — | — |
  | BD-08 (standard mode, 「600 次以上」) | an item | 3/3 | 2/2 | 1/1 |
  | PM-01 (a permission condition) | no item on the boundary | 3/3 | 2/2 | 1/1 |

- **Decision 013's Q1–Q4** are closed.

## Alternatives considered

Each was put to the maintainer as the other answer.

- **R1: treat 「并」 as 「，随后」** (012 M8 as worded; the formal review). Rejected. The Chinese-reader review and
  decision 010's reasoning go the other way, no model raises it on either text (0 of 13 runs), and it would put a
  question after every "A forwards to B and logs" sentence.
- **R2: ambiguous, to be raised** (the orchestrator's recommendation; the Chinese-reader review). Rejected by the
  maintainer on the reasons quoted above.
- **R2: 「随后」 always means the original actor.** Not the maintainer's position: it would have reversed 012 M1
  and M3 and withdrawn si7's paragraph.
- **R3: prescribe the actor in standard mode as well.** Rejected: the standard threshold asks whether readers
  would disagree, and the reader review found the example's second reading weak.
- **R4: raise it.** Rejected: a vague condition of the same kind (「若导出队列较长，也可以…」) is not raised
  (010 M5), and a more exact one should not draw more questions.

## Limitations

- **The orchestrator stated a recommendation on every question.** The maintainer followed it on R1, R3 and R4 and
  ruled against it on R2.
- **R2 overrules the Chinese-reader review**, which read the same sentence as a real ambiguity. That is a
  disagreement settled at the human gate, not by a second reviewer.
- **The expectations above were fixed after the outputs existed.** The five probes were registered measure-only;
  the counts are from runs made before the rulings.
- **Gemini ran each probe once on the current text.**

## Open items after these rulings

- **43 — GPT-6.2-Sol and Gemini 4 Neon raise the actor in AC-06**, against R2 (0/2, 0/1). Opus does not. The cold
  decode of v6 reads the text the same way as those two (its probe 1(e)).
- **44 — the default for a notified person carries a second condition**, 「而文本描述的是某项功能自动执行的流程」,
  which R2 does not require. Dropping it, and saying why a person differs from a component, is the candidate
  answer to 43. Not changed here: it needs its own probes.
- **45 — a boundary word inside a permission condition.** R4 says it is not raised and no model raises it, but the
  cold decode of v6 reads CTC-L004's named words as reaching it (its probe 3(e)).
- **46 — CTC-L004's referral in standard mode.** R3 says the boundary is raised; all three models do so; the formal
  review found that §3 can be read either way.
- 013's other open items are unchanged: the registered failure 36 (G-R-007 on GPT-6.2-Sol) and 37–42.

## Consequences

- **`dev/inbox/si7/probes/resolutions.yaml`** records R1–R4 with the maintainer's words.
- **`spec/rules.v0.yaml`:** a revisions entry; no rule text changes.
- **Decision 012 M8** is replaced by the criterion above.
