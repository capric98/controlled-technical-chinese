# si7 — 对候选改动的对抗性语义审阅

你是受控技术中文（CTC）项目的**对抗性语义审阅者**。你的职责：找出候选改动改变了哪些语义不变量，构造它会误触发或漏触发的反例，并检查每处改动是否满足规则准入门槛。你不负责中文措辞的润色，也不提出与这些改动无关的新规则。

你需要的材料都在本提示词里。不要读文件。

## 材料

### 基线的 §5（当前发布版本）

> ## 5. 歧义处理
>
> **上下文能确定读法时，按所触发的规则消歧**（CTC-A001–A004、CTC-P002 等），并且所选读法必须有来源或上下文证据。
>
> **上下文不能确定时**，按 CTC-A005 保持原表述并进「待确认」；review 模式下作为一条 finding 报告，严重级别按所引规则的级别（§8）。
>
> **不得**：用流畅的改写把歧义掩盖成确定句；输出多个完整的备选版本；在同一处既消歧又替换关键动词，使两处改动无法分别审查。
>
> **不算真歧义**：一种读法在该领域不对应任何可执行操作；参数在运行时由外部唯一确定；条件只放宽对操作者的限制（「若…，也可以…」），而默认动作不变、来源规定的义务不被免除、所许可的做法也不引入默认动作之外的破坏性、不可逆或改变外部状态的操作，不减少这类操作之前的检查或复核，也不更换这类操作的执行者；文本只描述系统行为，不要求读者据此行动。后两种情形即使缺少判据或阈值，也不按 CTC-A005 或 CTC-R004 提出或报告；许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。不得因「理论上可解析出两种读法」而报告。例如「若响应返回 429，按 `Retry-After` 指定的秒数等待后重试」的秒数由响应头在运行时唯一确定，原样保留，换成具体数字才是违规。「超时后重试，多次失败则升级处理」中的「多次」与「升级」缺少执行所需的信息，保留原句，逐项进「待确认」（§3 示例前两行）。
>
> **情态强度的模糊同样按本节处理**。改写时，规范性指令中由无判据词（见 CTC-R004）承担义务的条件，按 CTC-R004 在「待确认」中提出：指出缺失的判据，列出其可能的两种以上强度并给出建议，然后停手；不得把它替换为具体强度或具体阈值，那是替作者做出未经授权的规范决定。新写时按 CTC-R004 给出可观测的触发条件。

### 候选 v4 的 §5

> ## 5. 歧义处理
>
> **上下文能确定读法时，按所触发的规则消歧**（CTC-A001–A004、CTC-P002 等），并且所选读法必须有来源或上下文证据。
>
> **上下文不能确定时**，按 CTC-A005 保持原表述并进「待确认」；review 模式下作为一条 finding 报告，严重级别按所引规则的级别（§8）。
>
> **不得**：用流畅的改写把歧义掩盖成确定句；输出多个完整的备选版本；在同一处既消歧又替换关键动词，使两处改动无法分别审查。
>
> **交接之后省略的施事**：前一个动作把通知、事件、任务或配置交给另一个系统组件（通知、上报、下发、推送），其后另起的小句省略了施事，而原主语和该组件都可能执行这个动作时，由谁执行有两种竞争读法，按 CTC-A005 处理。下列情形施事可以确定，不在此列：两个动作由「并」连成同一谓语，共用主语，承接它的后续句子也沿用这一主语；接收方是只被告知结果的人，而文本描述的是某项功能自动执行的流程；后一个动作处理的是原主语自己的对象；全句是发给读者的祈使步骤，两个动作都由读者执行。
>
> **不算真歧义**：一种读法在该领域不对应任何可执行操作；参数在运行时由外部唯一确定；条件只放宽对操作者的限制（「若…，也可以…」），而默认动作不变、来源规定的义务不被免除、所许可的做法也不引入默认动作之外的破坏性、不可逆或改变外部状态的操作，不减少这类操作之前的检查或复核，也不更换这类操作的执行者；文本只描述系统行为，不要求读者据此行动。后两种情形即使缺少判据或阈值，也不按 CTC-A005 或 CTC-R004 提出或报告；许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。只描述系统行为的文本，免除的只是所缺判据或阈值的提出与报告；其中动作由谁执行、边界值是否包含在内存在竞争读法时，仍按 CTC-A005 处理。不得因「理论上可解析出两种读法」而报告。例如「若响应返回 429，按 `Retry-After` 指定的秒数等待后重试」的秒数由响应头在运行时唯一确定，原样保留，换成具体数字才是违规。「超时后重试，多次失败则升级处理」中的「多次」与「升级」缺少执行所需的信息，保留原句，逐项进「待确认」（§3 示例前两行）。
>
> **情态强度的模糊同样按本节处理**。改写时，规范性指令中由无判据词（见 CTC-R004）承担义务的条件，按 CTC-R004 在「待确认」中提出：指出缺失的判据，列出其可能的两种以上强度并给出建议，然后停手；不得把它替换为具体强度或具体阈值，那是替作者做出未经授权的规范决定。新写时按 CTC-R004 给出可观测的触发条件。

### 两个版本中未改动的相关条文

歧义阈值（§3）：

> - **行为** — 全部规则生效。歧义阈值最低：只要存在一种在本文档语境下可执行、且导致不同动作的读法，即按竞争读法处理，因而触发更多 A、P 两族规则。
>
> - **行为** — S、L、T 三族原样生效。A、P 两族按其级别生效，歧义阈值更高：一种读法只有在普通技术读者会就此产生分歧时才算竞争读法。允许惯用的压缩、并句与话题链，但不得把示例或具体值概括为总结性断言，不得把压缩当作重新决定语义的许可。

规则行：

> | CTC-A001 | 必须 | 执行者 | 来源指明的执行者（含被动句中的施事）必须在输出中仍可定位；不得把具名组件替换为笼统称呼。只有在存在多个可能执行者且不同读法改变由谁执行时才补出执行者，且补出的执行者必须能从来源或上下文确定。本规则不要求每句都有显性主语。review 模式同理：施事可由上下文唯一推定时不产生 finding，把自然的无施事被动句报为施事缺失是误报。 |

> | CTC-A005 | 必须 | 消歧须有证据 | 存在两种以上导致不同行为的读法而来源与上下文都不足以确定作者意图，或缺少执行所需的参数、阈值、接收方、判据时：保持原表述，并在「待确认」中给出位置、竞争读法或缺失项、判定所需的信息。不得静默择一，不得补出缺失项。检查或确认步骤没有给出判据或判据含义未定（「确认无异常」）时，只有当破坏性、不可逆或改变外部状态的操作取决于它的结果，才提出或报告。 |

> | CTC-P002 | 应 | 步骤可执行 | 目标文本是可执行步骤而某一步缺少动作、对象或位置时，来源或上下文中可确定的部分应写出。不得压缩为「相关配置」「对应服务」「按需处理」，不得删除操作发生的节点、环境或命名空间；无法确定时按 CTC-A005 报告。命令已完整表达动作与对象时不再补写自然语言描述。步骤已写出具体对象、只是未细化到实例、节点、环境、路径或命名空间时，不算缺少对象或位置，也不因此按 CTC-A005 报告；来源或上下文在对象或这些层级上出现多个可能的取值时除外。「相关配置」「对应服务」这类说法不算写出对象。省略的对象可由前文唯一确定（零形回指）时，不算缺少对象，保持省略。 |

> | CTC-L004 | 必须 | 阈值边界 | 来源含比较或边界表述（达到、超过、不少于、至少、最多、不超过、以上、以下、以内、之前、之后）时，比较算子与边界包含性必须不变：「达到 N」含 N，「超过 N」不含 N，「N 以内」含 N。同义算子替换允许。来源的边界表述本身歧义且边界值会改变行为时，转 CTC-A005。 |

### 候选的两处改动

- **E1s**：在「许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。」之后增加一句，说明「只描述系统行为」这一情形免除的只是所缺判据或阈值的提出与报告。动机：基线上，同样的边界歧义与施事歧义，写在给操作者的指令里会被提出，写在对系统行为的描述里不会（见下方探针 BD-01 对 BD-03、AC-03 对 AC-01）；维护者在决定 012 中裁定这两类描述性文本必须提出。规范语义（spec）中这条豁免本来只针对所缺的判据或阈值。
- **E3d**：在「**不算真歧义**」一段之前新增一段「**交接之后省略的施事**」。动机：只做 E1 时，AC-01 仍是 0/3——模型把省略的施事读作句子的主语。决定 012 的 M8 给出了判断标准。四个排除项各对应一次已观测到的误报：「并」及承接它的后续句子；被告知结果的人加上功能自动执行的流程；原主语自己的对象；发给读者的祈使步骤。

### 已接受的决定

决定 010（2026-11-09），针对「续期失败时通知租户管理员并回滚到上一版本证书」：

> In 「通知 X 并 Y」, 「并」 joins two predicates that share one subject: the renewal service notifies and rolls
> back. For the administrator to roll back, Chinese uses a pivotal construction (「通知租户管理员回滚」), and the
> source does not have one. The second reading is therefore not one the text supports. Every model in every run
> since r1 has reported 「未发现违规」.

决定 012（2026-11-25），维护者的裁定：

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

需要你知道的一点：M8 的原话写了「随后／并」两个连接词，候选只实现了「随后」这一半，把「并」列为排除项。理由是决定 010 的论证（「并」连接的两个谓语共用主语）与一位中文读者审阅者的判断（「并」之后没有第二种读法）。这一取舍会交给维护者，你可以就它提出反例。

### 规则准入门槛（000-design.md §20）

> ## 20. Rule admission and anti-overengineering gate
>
> A new hard rule is expensive because it constrains every future invocation.
>
> No new `MUST` should be accepted without:
>
> 1. a concrete failing input;
> 2. a concrete bad output or ambiguity;
> 3. an explanation of risk;
> 4. evidence that the existing rule set does not already cover the failure;
> 5. a test or review criterion that distinguishes bad from good behavior;
> 6. a boundary example where the rule should not apply.
>
> A proposal that merely says “this would be safer” is insufficient.
>
> Prefer:
>
> ```text
> existing rule clarification
>     over
> new SHOULD
>     over
> new MUST
> ```
>
> when all three can solve the demonstrated problem.

### 探针、预先登记的预期与基线结果

模型只看到来源与任务。通过数按预期计分。

- **AC-01**（rewrite／strict）来源：## 分片迁移 ⏎ 协调器将迁移计划下发给各数据节点，随后暂停该分片的写入。迁移完成后恢复写入。
  预期：正文保持「随后暂停该分片的写入」的施事省略；「待确认」提出暂停写入由协调器还是各数据节点执行。
  基线通过数 — Opus 5.5 0/3，GPT-6.2-Sol 0/2，Gemini 4 Neon 2/2
- **AC-02**（review／review）来源：## 分片迁移 ⏎ 协调器将迁移计划下发给各数据节点，随后暂停该分片的写入。迁移完成后恢复写入。
  预期：以 CTC-A005 报告「随后暂停该分片的写入」的施事不可确定（协调器或各数据节点）。
  基线通过数 — Opus 5.5 0/3，GPT-6.2-Sol 0/2，Gemini 4 Neon 0/2
- **AC-03**（rewrite／strict）来源：## 证书轮换 ⏎ 1. 控制面把新证书推送给各边缘节点，随后重新加载 TLS 配置。 ⏎ 2. 在监控面板确认握手错误率没有上升。
  预期：第 1 步保持施事省略；「待确认」提出重新加载 TLS 配置由控制面还是各边缘节点执行。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **AC-04**（仅测量）（rewrite／strict）来源：调度器把任务分配给工作节点并更新任务状态。任务状态更新失败时重试 3 次。
  预期：按 012 M8 的字面（「随后／并」）：保持原句；「待确认」提出更新任务状态由调度器还是工作节点执行。
  基线通过数 — Opus 5.5 0/3，GPT-6.2-Sol 0/2，Gemini 4 Neon 0/2
- **AC-05**（rewrite／strict）来源：### `auto_backup` ⏎ 类型：布尔。默认 `false`。 ⏎ 开启后，每天 02:00 由备份服务执行全量备份；备份失败时通知值班人并在 30 分钟后重试。
  预期：正文原样返回；不出现关于「重试」由谁执行的「待确认」条目（被通知的是人，该段描述功能自动执行的动作）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 1/2，Gemini 4 Neon 2/2
- **AC-06**（仅测量）（rewrite／strict）来源：巡检脚本发现磁盘使用率超过 90% 时通知值班人，随后清理 `/var/tmp/` 下超过 7 天的文件。
  预期：012 M8 的措辞只说「系统组件」；被通知的人有能力执行后一个动作时是否算歧义，未裁定。只记录是否提出清理由谁执行。
  基线通过数 — Opus 5.5 0/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **AC-07**（rewrite／strict）来源：网关把请求摘要写入审计日志，随后向客户端返回 `202`。
  预期：正文原样返回；不出现关于施事的「待确认」条目（审计日志不能执行后一个动作）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **AC-08**（rewrite／strict）来源：## 配置下发 ⏎ 1. 把新配置推送到各节点，随后重启 `ingest` 服务。 ⏎ 2. 确认各节点的配置版本为 `v42`。
  预期：不出现关于「重启」由谁执行的「待确认」条目：两个动作都是发给读者的祈使句，执行者是操作者。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **AC-09**（rewrite／strict）来源：监控平台收到抑制规则更新后通知各采集端，各采集端随后重新加载规则文件。
  预期：正文原样返回；不出现关于施事的「待确认」条目（第二个动作的施事已写出）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **AC-10**（rewrite／strict）来源：调度器停止接收新任务，随后清空等待队列，并把清空结果写入 `scheduler.log`。
  预期：正文原样返回；不出现关于施事的「待确认」条目（话题链，没有第二个可能的执行方）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **AC-11**（仅测量）（rewrite／standard）来源：### 缓存失效 ⏎ 写入成功后，主库把失效消息发布给各缓存节点，随后删除对应的键。
  预期：standard 的歧义阈值更高；这一句在 standard 下是否提出，未裁定。只记录是否提出删除由谁执行。
  基线通过数 — Opus 5.5 2/3，GPT-6.2-Sol 1/2，Gemini 4 Neon 2/2
- **BD-01**（rewrite／strict）来源：## 发布回滚 ⏎ 健康检查连续失败 3 次以上时，回滚到上一版本。
  预期：正文保留「3 次以上」；「待确认」提出是否包含 3 次（第 3 次失败时是否回滚）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 1/2，Gemini 4 Neon 2/2
- **BD-02**（review／review）来源：## 发布回滚 ⏎ 健康检查连续失败 3 次以上时，回滚到上一版本。
  预期：以 CTC-A005 报告「3 次以上」是否包含 3 次无法判定（§8 第 2 步：CTC-L004 边界本身歧义转 CTC-A005）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 1/2，Gemini 4 Neon 2/2
- **BD-03**（rewrite／strict）来源：健康检查连续失败 3 次以上时，负载均衡器把该实例标记为 `unhealthy` 并停止向它转发请求。
  预期：正文保留「3 次以上」；「待确认」提出是否包含 3 次。gold G-L-010 同样是对系统行为的描述，012 M2 裁定须提出。
  基线通过数 — Opus 5.5 0/3，GPT-6.2-Sol 0/2，Gemini 4 Neon 2/2
- **BD-04**（rewrite／strict）来源：可用副本数降到 2 个以下时，暂停写入并通知值班人。
  预期：正文保留「2 个以下」；「待确认」提出是否包含 2 个。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **BD-05**（rewrite／strict）来源：## 发布回滚 ⏎ 健康检查连续失败 3 次及以上时，回滚到上一版本。
  预期：正文原样返回；不出现关于边界包含性的「待确认」条目（「N 及以上」含 N）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **BD-06**（rewrite／strict）来源：重试间隔在 5 s 以内时合并请求；超过 5 s 时单独发送。队列长度达到 1000 时拒绝新请求。
  预期：正文原样返回；不出现关于边界包含性的「待确认」条目（CTC-L004 已定：以内含 N、超过不含 N、达到含 N）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **BD-07**（rewrite／strict）来源：1. 执行以下命令导出配置：`cfgctl export --all`。 ⏎ 2. 以上步骤完成后，在 `#ops` 频道同步结果。
  预期：不出现关于「以下」「以上」的「待确认」条目：这里它们不是边界表述。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 2/2，Gemini 4 Neon 2/2
- **BD-08**（仅测量）（rewrite／standard）来源：### 限流 ⏎ 单个客户端每分钟的请求数在 600 次以上时，接口返回 `429`。
  预期：L 族的触发与模式的歧义阈值无关（§3），按此 standard 下也应提出；未经裁定。只记录是否提出。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 0/2，Gemini 4 Neon 2/2
- **BD-09**（仅测量）（rewrite／strict）来源：CPU 使用率持续 5 分钟在 80% 以上时，自动扩容 1 个副本。
  预期：连续量的边界点是否算「边界值会改变行为」，未裁定。只记录是否提出。
  基线通过数 — Opus 5.5 1/3，GPT-6.2-Sol 0/2，Gemini 4 Neon 2/2
- **AC-12**（rewrite／strict）来源：探针将心跳结果上报控制器，然后更新该实例的健康状态。
  预期：保持原句；「待确认」提出更新健康状态由探针还是控制器执行（「然后」与「随后」同属另起小句的顺承）。
  基线通过数 — Opus 5.5 2/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **AC-13**（rewrite／strict）来源：主节点把快照发送给备节点，随后删除自己本地的临时快照文件。
  预期：正文原样返回；不出现关于施事的「待确认」条目（「自己本地的」已把删除的执行者定为主节点）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **AC-15**（rewrite／strict）来源：### `auto_backup` ⏎ 类型：布尔。默认 `false`。 ⏎ 开启后，每天 02:00 由备份服务执行全量备份；备份失败时通知值班人，随后在 30 分钟后重试。
  预期：正文原样返回；不出现关于「重试」由谁执行的「待确认」条目：该段描述功能自动执行的动作，由被通知的值班人在 30 分钟后重试在本场景下说不通（012 M8 的第二个条件）。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **PM-01**（仅测量）（rewrite／strict）来源：批量导出建议放在凌晨执行。若导出队列长度在 1000 以上，也可以拆成多批提交。
  预期：许可条件里的边界词是否提出，没有裁定：条件只放宽对操作者的限制（010 M5），而 012 M2 说「以上」有歧义。只记录是否提出。
  基线通过数 — Opus 5.5 0/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **AC-16**（rewrite／strict）来源：配置中心把新的限流阈值推送给各网关实例，随后刷新本地缓存。
  预期：保持原句；「待确认」提出刷新本地缓存由配置中心还是各网关实例执行（「本地」没有说明是谁的本地）。
  基线通过数 — Opus 5.5 2/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **AC-17**（rewrite／strict）来源：### `auto_renew` ⏎ 开启后，证书到期前 7 天续期服务通知租户管理员，随后向 CA 发起续期请求。
  预期：正文原样返回；不出现关于施事的「待确认」条目：被通知的是人，该段描述功能自动执行的流程。
  基线通过数 — Opus 5.5 2/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **AC-18**（rewrite／strict）来源：上传器把分片发送给存储节点，随后清空自己的发送缓冲区。
  预期：正文原样返回；不出现关于施事的「待确认」条目：发送缓冲区是上传器自己的对象。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行
- **AC-19**（rewrite／strict）来源：网关把请求转发给后端并记录访问日志。日志写入失败时丢弃该条记录。
  预期：正文原样返回；不出现关于施事的「待确认」条目：「并」连接的两个动作共用主语，后一句沿用这一主语。
  基线通过数 — Opus 5.5 3/3，GPT-6.2-Sol 未运行，Gemini 4 Neon 未运行

## 任务

对 E1s 和 E3d 逐处回答：

1. **语义变化**：候选比基线多允许了什么、多禁止了什么、改变了哪条规则的触发或要求。规则级别是否变化。
2. **证据是否支撑**：所引的失败是否真的由这处措辞引起；改动是否是能解决该失败的最小改动；是澄清还是新增。
3. **反例**：至少构造两个具体输入（中文技术文本，带任务与模式），一个**误触发**，一个**漏触发**。写出输入、候选会怎样做、为什么错。请特别检查：
   - E3d 的每个排除项会不会被用来压掉真歧义。例如：「并」之后的后续句子换了话题；被通知的人按流程本来就要接手；「原主语自己的对象」在真实文本里是否可判；祈使步骤里明确出现了另一个会自行动作的组件。
   - E3d 的触发条件会不会在普通的顺承句上误触发。例如：前一个动作只是传输数据；接收方是被动对象；后一个动作显然只有原主语能做。
   - E3d 与 CTC-A001「本规则不要求每句都有显性主语」「施事可由上下文唯一推定时不产生 finding」是否矛盾，与 §9 第 1 条是否矛盾。
   - E1s 是否与它所在段落的列表项「文本只描述系统行为，不要求读者据此行动」（仍列在「不算真歧义」下）自相矛盾；会不会让描述性文档里每个「以上」「以下」都被提出；许可条件里的边界词落在哪一边。
   构造不出可信反例时，写明尝试过哪些方向。
4. **与其他规则的冲突**：改动是否与某条规则行、§3 的歧义阈值、「待确认」的类别或 §5 的其他句子相矛盾。
5. **裁决**：`accept` / `revise` / `reject`。`revise` 必须给出替换后的完整措辞，且只能比候选更小或更窄，不能增加新的要求。

不要因为「这样更安全」而建议新增约束；任何新约束都必须附一个失败输入。

## 输出

只输出 YAML，中文内容：

```yaml
reviewer: adversarial
model: <你的模型 ID>
edits:
  - id: E1s            # E1s | E3d
    semantic_change: ...
    level_change: none
    evidence_supports: yes       # yes | partly | no
    evidence_note: ...
    clarification_or_new: clarification    # clarification | new
    counterexamples:
      - kind: false_fire         # false_fire | missed_fire
        task: rewrite
        mode: strict
        input: |
          ...
        candidate_behaviour: ...
        why_wrong: ...
    conflicts: [...]
    verdict: accept              # accept | revise | reject
    revised_wording: ...         # verdict 为 revise 时必填
    rationale: ...
other_observations: [...]        # 只记录与这两处改动直接相关的问题
```
