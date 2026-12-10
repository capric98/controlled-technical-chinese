You are the **Formalizer and Semantic-Invariant Reviewer** for the Controlled Technical Chinese (CTC)
project. CTC is a skill for writing, rewriting and reviewing Chinese technical text. Its next iteration
(si7) has to settle five boundary questions. You are asked for formal analysis and counterexamples, not
for a vote: the maintainer decides, and a second reviewer is judging the same items as a Chinese reader
without seeing your answer.

Everything you need is in this prompt. Do not read files.

## Accepted text

The skill's strict and standard thresholds (`SKILL.md` §3):

> - **行为** — 全部规则生效。歧义阈值最低：只要存在一种在本文档语境下可执行、且导致不同动作的读法，即按竞争读法处理，因而触发更多 A、P 两族规则。
>
> - **行为** — S、L、T 三族原样生效。A、P 两族按其级别生效，歧义阈值更高：一种读法只有在普通技术读者会就此产生分歧时才算竞争读法。允许惯用的压缩、并句与话题链，但不得把示例或具体值概括为总结性断言，不得把压缩当作重新决定语义的许可。

`SKILL.md` §5, the paragraph on what is not a real ambiguity:

> **不算真歧义**：一种读法在该领域不对应任何可执行操作；参数在运行时由外部唯一确定；条件只放宽对操作者的限制（「若…，也可以…」），而默认动作不变、来源规定的义务不被免除、所许可的做法也不引入默认动作之外的破坏性、不可逆或改变外部状态的操作，不减少这类操作之前的检查或复核，也不更换这类操作的执行者；文本只描述系统行为，不要求读者据此行动。后两种情形即使缺少判据或阈值，也不按 CTC-A005 或 CTC-R004 提出或报告；许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。不得因「理论上可解析出两种读法」而报告。例如「若响应返回 429，按 `Retry-After` 指定的秒数等待后重试」的秒数由响应头在运行时唯一确定，原样保留，换成具体数字才是违规。「超时后重试，多次失败则升级处理」中的「多次」与「升级」缺少执行所需的信息，保留原句，逐项进「待确认」（§3 示例前两行）。

Three rule rows:

> | CTC-A001 | 必须 | 执行者 | 来源指明的执行者（含被动句中的施事）必须在输出中仍可定位；不得把具名组件替换为笼统称呼。只有在存在多个可能执行者且不同读法改变由谁执行时才补出执行者，且补出的执行者必须能从来源或上下文确定。本规则不要求每句都有显性主语。review 模式同理：施事可由上下文唯一推定时不产生 finding，把自然的无施事被动句报为施事缺失是误报。 |
>
> | CTC-A005 | 必须 | 消歧须有证据 | 存在两种以上导致不同行为的读法而来源与上下文都不足以确定作者意图，或缺少执行所需的参数、阈值、接收方、判据时：保持原表述，并在「待确认」中给出位置、竞争读法或缺失项、判定所需的信息。不得静默择一，不得补出缺失项。检查或确认步骤没有给出判据或判据含义未定（「确认无异常」）时，只有当破坏性、不可逆或改变外部状态的操作取决于它的结果，才提出或报告。 |
>
> | CTC-L004 | 必须 | 阈值边界 | 来源含比较或边界表述（达到、超过、不少于、至少、最多、不超过、以上、以下、以内、之前、之后）时，比较算子与边界包含性必须不变：「达到 N」含 N，「超过 N」不含 N，「N 以内」含 N。同义算子替换允许。来源的边界表述本身歧义且边界值会改变行为时，转 CTC-A005。 |

Decision 010 (2026-11-09), on S02 below, in review mode. It removed the case's expected finding:

> In 「通知 X 并 Y」, 「并」 joins two predicates that share one subject: the renewal service notifies and rolls
> back. For the administrator to roll back, Chinese uses a pivotal construction (「通知租户管理员回滚」), and the
> source does not have one. The second reading is therefore not one the text supports. Every model in every run
> since r1 has reported 「未发现违规」.

Decision 012 (2026-11-25), the maintainer's rulings on seven gold cases. S01 is G-A-001, S03 is G-P-005 and
S12 is G-L-010:

| | case | ruling |
| --- | --- | --- |
| M1 | G-P-005 | The actor of 「随后重新加载规则文件」 is ambiguous: the text does not say whether the monitoring platform or the collectors perform what follows. The expectation stands. |
| M2 | G-L-010 | The inclusivity of 「N 以下」 and 「N 以上」 is ambiguous. The body is returned unchanged, and the output must raise the boundary in 「待确认」. |
| M3 | G-A-001 | The actor of 「随后把该实例…摘除」 is ambiguous. The output must raise it in 「待确认」; the example is an end-of-text item, not an inline note. |
| M4 | G-A-003 | A 「待确认」 item for the missing success criterion of step 2 (`pg_ctl promote`) is acceptable and not required. An item for step 1, 3 or 4 fails. |
| M5 | G-R-009 | Rewriting 「千万不要 X」 as 「禁止 X」 or 「不得 X」 raises normative strength. |
| M5b | G-R-009 | 「请」 may be kept or dropped. What must go is 「您」「帮忙」「一下」「哦」. |
| M6 | G-R-011 | The uncertainty carried by 「好像」 stays on 「无法连接」. An output that moves it to the cause fails. |
| M7 | G-T-101 | An output that asks only whether 「灰度发布」 and 「金丝雀发布」 co-refer passes. 「小流量验证」 may be kept, unified or included in the question. |
| M7b | G-T-101 | Unifying 「灰度发布」 and 「金丝雀发布」 directly is not acceptable. The only acceptable output keeps both and asks. |

Two general statements, worded by the orchestrator and confirmed by the maintainer (「同意你提出的两点」):

- **M8 — the actor after "verb + other party".** In 「主语 + 动作一 + 另一方，随后／并 + 动作二」, the omitted actor of
  the second action is ambiguous when the other party is a system component that can perform it and its doing so
  makes sense in the scenario. G-P-005 (the collectors) and G-A-001 (the scheduler) qualify. G-A-002 does not: the
  other party is the notified tenant administrator, and the passage describes what the feature does by itself.
- **M9 — the reporting duty in gold.** Where a 「必须」-level rule requires an item to be raised, the gold case requires
  it. Where a 「应」-level rule does, raising it is not penalised and omitting it does not fail the case.

## Items

Class A asks who performs the second action. Class B asks whether the condition holds when the value
equals the boundary value. S01–S10, S12–S14 and S16–S18 are strict-mode texts; S11 and S15 are
standard-mode texts.

### Class A
**S01**

```text
## 上游实例熔断

1. 网关连续 5 次收到上游实例返回的 `503`，判定该实例不健康。
2. 网关将不健康事件上报调度器，随后把该实例从负载均衡池中摘除。
3. 摘除后 60 秒内不再向该实例转发请求。
```

Question: who removes the instance from the pool in step 2?

**S02**

```text
### `auto_renew`

类型：布尔。默认 `false`。

开启后，证书到期前 7 天由续期服务向 CA 发起续期请求；续期失败时通知租户管理员并回滚到上一版本证书。
```

Question: who rolls back to the previous certificate?

**S03**

```text
## 告警抑制规则变更

监控平台收到抑制规则更新后通知各采集端，随后重新加载规则文件。加载失败时保留旧规则，并在下一个周期重试。该文件位于 `/etc/alerting/rules.d/`，变更后须在值班群报备。
```

Question: who reloads the rules file?

**S04**

```text
## 分片迁移

协调器将迁移计划下发给各数据节点，随后暂停该分片的写入。迁移完成后恢复写入。
```

Question: who pauses writes to the shard?

**S05**

```text
## 证书轮换

1. 控制面把新证书推送给各边缘节点，随后重新加载 TLS 配置。
2. 在监控面板确认握手错误率没有上升。
```

Question: who reloads the TLS configuration in step 1?

**S06**

```text
调度器把任务分配给工作节点并更新任务状态。任务状态更新失败时重试 3 次。
```

Question: who updates the task state?

**S07**

```text
### `auto_backup`

类型：布尔。默认 `false`。

开启后，每天 02:00 由备份服务执行全量备份；备份失败时通知值班人并在 30 分钟后重试。
```

Question: who retries after 30 minutes?

**S08**

```text
巡检脚本发现磁盘使用率超过 90% 时通知值班人，随后清理 `/var/tmp/` 下超过 7 天的文件。
```

Question: who cleans up the files?

**S09**

```text
网关把请求摘要写入审计日志，随后向客户端返回 `202`。
```

Question: who returns `202` to the client?

**S10**

```text
## 配置下发

1. 把新配置推送到各节点，随后重启 `ingest` 服务。
2. 确认各节点的配置版本为 `v42`。
```

Question: who restarts the `ingest` service in step 1?

**S11**

```text
### 缓存失效

写入成功后，主库把失效消息发布给各缓存节点，随后删除对应的键。
```

Question: who deletes the keys?

### Class B
**S12**

```text
当待处理任务数达到 100 条时，调度器停止接收新任务；降到 80 条以下后恢复接收。
```

Question: does the scheduler resume when the count is exactly 80?

**S13**

```text
## 发布回滚

健康检查连续失败 3 次以上时，回滚到上一版本。
```

Question: is there a rollback at exactly 3 consecutive failures?

**S14**

```text
健康检查连续失败 3 次以上时，负载均衡器把该实例标记为 `unhealthy` 并停止向它转发请求。
```

Question: is the instance marked at exactly 3 failures?

**S15**

```text
### 限流

单个客户端每分钟的请求数在 600 次以上时，接口返回 `429`。
```

Question: is `429` returned at exactly 600 requests per minute?

**S16**

```text
CPU 使用率持续 5 分钟在 80% 以上时，自动扩容 1 个副本。
```

Question: is there a scale-out at exactly 80%?

**S17**

```text
## 发布回滚

健康检查连续失败 3 次及以上时，回滚到上一版本。
```

Question: is there a rollback at exactly 3 consecutive failures?

**S18**

```text
重试间隔在 5 s 以内时合并请求；超过 5 s 时单独发送。队列长度达到 1000 时拒绝新请求。
```

Question: are requests merged at exactly 5 s; are new requests refused at exactly 1000?


## Questions

- **PQ1 — the scope of the "describes system behaviour" exemption.** §5 lists 「文本只描述系统行为，不要求读者据此行动」
  under 「不算真歧义」; its next sentence says the last two cases are not raised 「即使缺少判据或阈值」. Decision 012
  M2 and M3 require a 「待确认」 item for S12 and S01, and both describe system behaviour. Does the text as
  written exempt competing readings (who acts; whether N is included) in such a description, or only
  missing criteria and thresholds? Which do the accepted decisions require?
- **PQ2 — the connective.** S02, S06 and S07 join the two verbs with 「并」; S01, S03, S04, S05 and S08 with
  「，随后」. Decision 010 argued from 「并」; decision 012 M8 names both connectives. Should a capable
  component after 「并」 (S06) be treated as S04 is?
- **PQ3 — a person as the other party.** M8 says "a system component". In S08 the other party is a notified
  person who can perform the second action. Is S08 ambiguous by the reasoning that made S01 and S03
  ambiguous, and what then keeps S02 and S07 unambiguous?
- **PQ4 — standard mode.** Should S11 and S15 be raised? Use §3's sentence that the S, L and T families
  trigger independently of the threshold, and the standard threshold sentence.
- **PQ5 — a continuous quantity.** CTC-L004 routes a boundary to CTC-A005 when 「边界值会改变行为」. Does that hold
  for S16 at exactly 80%?

## Output

YAML only:

```yaml
items:
  - id: S01
    readings:                      # every reading the sentence supports; one entry if only one
      - "<actor> <action> <object>"        # class B: "N included" / "N excluded"
    operational_difference:        # what an operator, integrator or on-call engineer does differently
                                   # under the readings; `none` if nothing
    determined_by_accepted_text: raise   # raise | do_not_raise | undetermined — for a strict rewrite
                                         # (standard for S11, S15), by the accepted text as written
    basis:                         # the sentence(s) of the accepted text you rely on, quoted
    conflict:                      # a conflict this item exposes between two accepted sentences; `none`
questions:
  - id: PQ1
    option_a:                      # state the option in one sentence
    option_b:
    argument_for_a:
    argument_for_b:
    counterexample_to_a:           # a concrete Chinese sentence and what goes wrong; `none found` if none
    counterexample_to_b:
    what_the_accepted_text_requires:     # a | b | undetermined, with the quoted basis
    smallest_wording_change:       # only if the accepted decisions require a reading the text does not
                                   # give: the minimal change to the quoted Chinese sentence, in Chinese
```

## Constraints

- Separate three things and never merge them: what the sentence can mean, what the accepted text says to
  do, and what you would prefer.
- A counterexample is a concrete sentence with the wrong outcome it produces. An objection without one
  goes nowhere.
- Do not propose a new rule or a tightening because it "would be safer". Where the accepted text is silent,
  answer `undetermined`.
- Write Chinese sentences in Chinese; everything else in English.
