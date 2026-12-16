# 受控技术中文（CTC）

> [English](./README.en.md)

用于写作、改写、翻译和审阅中文技术内容的 Agent Skill，具备语义保真、低歧义、术语一致与受控的流程语言。

CTC 不是一般意义上的「好中文」，也不是 ASD-STE100 的中文翻译。它是一套受限的技术语言系统，适用于误读会产生代价的文本：agent 指令、工具描述、SOP、runbook、排障步骤、告警与错误信息、API 文档，以及技术内容的中文翻译。

运行时交付物是一个自包含的单文件：[`SKILL.md`](./SKILL.md)。

## 它做什么

CTC 遵循单一的优先级顺序，低层不得覆盖高层：

```text
真值与语义不变量 → 操作清晰度 → 术语一致
→ 自然的技术中文 → 项目体例
```

三条判据使其具备可操作性：

- 更自然的句子若改变了真值条件，就不是改进。
- 更显式的句子若凭空造出一项要求，就不是改进。
- 更短的句子若丢掉一个条件或例外，就不是改进。

它以三种模式运行。**strict** 适用于 agent 指令、SOP、runbook 以及安全敏感操作。**standard** 适用于 API 文档、指南和说明性散文。**review** 适用于审计既有文本，只报告 finding，不改写任何内容。模式改变的是歧义阈值，而不是任何规则的强度。

29 条规则分属六族——语义、歧义、步骤、术语、逻辑与渲染——并统一受一条总则约束：**每一处改动必须能归因到一条规则，未触发任何规则的文本原样返回。**

## 它刻意不做什么

受控语言规范很容易因变得更严格而劣化。CTC 明确拒绝了一系列诱人的约束，因为其中的每一项都会损害中文表达，却换不来任何精确度：

- 不要求每句都有显式主语——汉语中通过话题链承前省略主语是正常且首选的；
- 不强制「一句一动词」，否则会割裂连动结构；
- 不禁用被动语态，当受事是焦点时被动是自然的；
- 不强行在相邻步骤之间添加连接词，否则会将时序误升为因果；
- 不换算单位，即便算术上完全精确；
- 不统合指称不同概念的近义词；
- 不通过擅自选定一种读法来消解真歧义——只报告歧义并停手。

最后一条最为严格。当来源存在歧义且上下文无法确定时，CTC 保留原表述，并追加一个 `待确认` 列表，指明分歧读法以及可判定所需的信息。替作者做选择等于凭空制造事实。

## 使用方法

本仓库目录名与 `SKILL.md` frontmatter 中的 `name` 一致，因此仓库根目录本身就是有效的技能目录。可以将整个 `controlled-technical-chinese/` 目录放入 agent skills 位置，或者运行以下命令生成仅包含运行时产物的安装目录：

```bash
bash tools/package.sh      # writes dist/controlled-technical-chinese/ and validates it
```

该 skill 自包含，且与模型无关。它在运行时不依赖本仓库中的任何其他内容。

## 构建方式

本项目面临的核心风险是：由模型设计写作标准时，会把自身的盲点复刻到标准之中。开发流程正是围绕这一风险而构建的。

三个模型承担不对称的角色——Claude Opus 编写规范，GPT-5.6 Sol 形式化不变量并对其发起攻击，Gemini 3.7 Flash 进行中文渲染与审阅——每个模型在看到其他模型的工作之前，均**独立**生成初稿。分歧按类型归类，并由对应的权威方解决，绝不采取多数表决。值得保留的分歧记录保存在 [`eval/disagreements/`](./eval/disagreements/) 中。

该流程立竿见影。在第一轮中，自然度审阅方被要求在明确不改变语义的指令下列出中文写作缺陷，并对每个条目声明了 `meaning_delta: none`。独立审阅发现了六处改变情态、删除执行者、将描述转为禁令或泛化数量的条目（[D001](./eval/disagreements/D001-naturalness-vs-modality.md)）。`SKILL.md` 因此写明：模型自身关于是否保持语义的评估不得作为证据采纳；语义验证必须是对照来源的独立一遍。

### 开发目录结构

```text
SKILL.md              运行时产物——唯一的发布文件
docs/decisions/       做出各项选择的原因；000 为基础设计
spec/                 结构化形式的权威规则语义，以及冻结的规则 ID
eval/gold/            涵盖 12 个缺陷类别的 56 个 gold 用例
eval/mutations/       用于评估各类检出率而生成的单缺陷变异体
eval/disagreements/   作为项目记忆保留的分类型跨模型分歧
tools/                确定性检查工具与评测框架
dev/                  角色提示词，以及作为证据保留的原始独立模型输出
```

### 运行检查

```bash
python3 tools/check_skill.py                          # format and rule-ID gates
bash tools/package.sh                                 # + skills-ref validation
uv run tools/ctc_eval.py run --model claude --run-id r1
uv run tools/ctc_eval.py bundle --run-id r1
uv run tools/ctc_eval.py judge  --run-id r1 --judge gpt --exclude-self
uv run tools/mutate.py --from eval/gold --out eval/mutations/generated.yaml
```

确定性属性——受保护标记、数量、阈值边界——由代码进行检查。省略的执行者是否存在歧义，或者改写是否引入了无依据的隐含命题，则由未参与生成该输出的模型来判定。

大约每三个用例中就有一个是**过度编辑陷阱**：来源本身已经正确，任何改写都算失败。如果没有这些用例，评测就会悄然奖励最大程度的显式化，而这正是本项目旨在防止的失败模式。

## 状态

`SKILL.md` 通过了格式、语义、歧义、自然度以及自托管门禁。在来自三个模型的 147 个输出中，未出现任何确定性失败，语义通过率为 80–88%，由 45 个单缺陷变异体构成的变异语料库检出率为 45/45。完整评估见 [`eval/reports/release-gates.md`](./eval/reports/release-gates.md)。

以上结果测于 2026-08-29 的版本。当前的 `SKILL.md` 在 si1 合并结果（[决策 006](./docs/decisions/006-si1-merged-iteration.md)）上依次做了六轮迭代：

- si2（[决策 007](./docs/decisions/007-si2-review-routing-and-p002-boundary.md)，[报告](./eval/reports/si2-summary.md)）：审阅中无法确定的问题统一按 `CTC-A005` 报告，`CTC-P002` 只针对真实的缺口触发。
- si3（[决策 008](./docs/decisions/008-si3-register-r004-class-status-scope.md)，[报告](./eval/reports/si3-summary.md)）：
  - 把状态提示归入 strict；
  - 把 `CTC-R004` 的无判据词改为开放类；
  - 在 `CTC-R003` 中加入口语腔。
- si4（[决策 009](./docs/decisions/009-si4-criteria-bounds-metric-conditions-terminology.md)，[报告](./eval/reports/si4-summary.md)）：
  - 检查或确认步骤缺少判据、且没有破坏性或不可逆操作取决于它时，改写与审阅都不再提出；
  - 用程度词描述运行指标而未给出阈值的触发条件（「负载过高时」）统一按 `CTC-A005` 处理；
  - 理顺自托管反复报告的术语与 frontmatter 措辞。
- si5（[决策 010](./docs/decisions/010-si5-permission-description-exemptions-guarded-threshold.md)，[报告](./eval/reports/si5-summary.md)）：
  - 只放宽操作者限制的许可条件（「若…，也可以…」）和只描述系统行为的文本，缺少阈值时不再提出或报告；许可的是破坏性、不可逆或改变外部状态的操作，或免除了来源规定的义务时，照常报告；
  - 缺判据的报告门槛与 `CTC-P004` 守护的操作对齐（含重启、扩缩容、发布）；
  - 可由前文唯一确定的省略对象保持省略；审阅中同指不明的术语差异按 `CTC-T001` 报告；全文统一用「规范强度」。
- si6（[决策 011](./docs/decisions/011-si6-permission-increment-emergency-authorisation-description.md)，[报告](./eval/reports/si6-summary.md)）：
  - 许可豁免改为看许可的做法相对默认动作多了什么：只改变做法的许可（分批、提前）不报告；引入新的危险操作、减少这类操作之前的检查或复核、或更换执行者的许可照常报告；
  - 「紧急时」列入 `CTC-R004` 的无判据词；
  - 没有指明条目或目标强度的强度调整授权不改正文，在「待确认」中请调用方指明；
  - frontmatter 的 `description` 补上 §1 的不适用范围。
- si7（[决策 013](./docs/decisions/013-si7-system-description-exemption-handoff-actor-boundary-words.md)，[报告](./eval/reports/si7-summary.md)），首次用三个模型运行（Claude Opus 5.5、GPT-6.2-Sol、Gemini 4 Neon），并由不同模型交叉评判：
  - 只描述系统行为的文本，免于提出或报告的只有所缺的判据或阈值；这类文本中的竞争读法（由谁执行、是否包含边界值）照常提出；
  - 前一个动作把通知、事件、任务或配置交给另一个组件，其后的小句省略了执行者，而双方执行都说得通时，按竞争读法提出；有四种情形默认仍由原执行者执行：两个动作由「并」连成同一谓语、接收方是被通知的人而文本描述功能自动执行的流程、后一个动作处理原执行者自己的对象或延续它原有的工作、两个动作都是祈使步骤；
  - `CTC-L004` 写明「N 以上」「N 以下」的边界包含性有歧义。

对照 gold 语料库，在只用 Claude Opus 5.5 运行和评判的条件下，si6 候选的完整运行通过 56/56，没有确定性失败，自然度均分 4.68；si5 候选为 56/56、4.70，si4 的各次完整运行为 53–55/56，单次运行之间本身会相差两到三个用例。G-T-101 的金标按决策 009 修订，与决策 004 §3 对齐；自 r1 起每次都失败的 G-A-002 按决策 010 修订。

2026-11-25，Claude Fable 5.2 独立审阅了 gold 语料库（gr1，[决策 012](./docs/decisions/012-gr1-gold-audit-maintainer-rulings.md)）：38 个用例接受，11 个建议小修，7 个交维护者裁决。维护者对这 7 个用例作了裁定：G-L-010、G-A-001、G-A-003、G-R-009、G-R-011、G-T-101 的金标据此修订，G-P-005 维持原样。修订后的 7 个用例用 si6 的 `SKILL.md` 各运行了 3 次，运行与评判均为 Claude Opus 5.5（[报告](./eval/reports/gr1-summary.md)）：没有确定性失败；G-A-003、G-R-009、G-R-011、G-T-101 为 3/3，G-P-005 为 2/3，G-L-010 为 1/3，G-A-001 为 0/3。其余 49 个用例没有重跑，上面的 56/56 测的是修订前的语料库。这些裁定解决的是七个争议点，不等于语料库经过了人工审阅。

对照修订后的语料库，si7 候选的完整运行结果如下：Claude Opus 5.5 运行、GPT-6.2-Sol 评判，通过 55/56，没有确定性失败，自然度均分 4.70；GPT-6.2-Sol 运行、Claude Opus 5.5 评判，通过 52/56，有 1 个确定性失败。G-A-001、G-L-010、G-P-005 在两个模型上合计都是 5/5，在 si6 的文本上分别是 0/5、2/5、2/5。已登记一个失败：GPT-6.2-Sol 在 G-R-007 上多报一条 WARNING，7 次中有 5 次，在 si6 的文本上是 8 次中 1 次；Claude Opus 5.5 是 7 次中 0 次。GPT-6.2-Sol 未通过的 4 个用例中，有 3 个在 si6 的文本上同样不通过：它会改动应当原样返回的文本，也会未经确认就合并术语。

2026-12-16 补上了评测本身的两个缺口（jc1，[决策 015](./docs/decisions/015-jc1-judge-prompt-v2-pass-condition.md)，[报告](./eval/reports/jc1-summary.md)）：评判方现在能看到每个用例的 `invalid_transformations`；输出带有多余的「待确认」条目即判该记录失败；最终结论由评测框架根据评判方的各项判定计算（`dev/prompts/judge-semantic.v2.md`；`judge --prompt v1` 可复现此前的运行）。用新提示词、由 GPT-6.3-Astra 与 Claude Opus 5.5 重新评判 si7 完整运行的同一批 112 个输出，通过数为 51/56 与 50/56，上文的数字是 55/56 与 52/56。新增的 6 个失败中，3 个是带有多余「待确认」条目的输出，旧提示词记录了却仍判通过；2 个是对边界性条目的判断，其中 1 个在同一评判方的两次运行之间发生了变化；1 个与这次改动无关。此后的通过数与上文的数字不可直接比较。

这**不是**经过验证的发布版本。gold 语料库经过了 agent 审阅以及两个模型之间的交叉审计，但**未经人工审阅**，而所有其他门禁都是对照该语料库进行衡量的——对照未经审阅的预期来衡量，门禁反映的是预期本身，而不是产物。这是当前的阻塞项。与此并行记录了三个更小范围的差距：因缺少第四个模型，GPT 的输出未被裁决；一个模型的扫描覆盖了 56 个用例中的 35 个；反向解码阶段是由 Claude 阅读 Claude 渲染出的散文。si7 对当前文本补上了其中两项：每个输出都由没有产生它的模型评判，反向解码由 GPT-6.2-Sol 完成。

贡献者指南见 [`AGENTS.md`](./AGENTS.md)。新增的硬规则必须通过 [`docs/decisions/000-design.md`](./docs/decisions/000-design.md) §20 中的准入门禁：具体的失败输入、具体的错误输出、风险、现有规则未能覆盖该情况的证据、能够区分好坏的测试，以及规则不得触发的边界示例。「这样更安全」不足以作为理由。

## 许可证

[MIT](./LICENSE)
