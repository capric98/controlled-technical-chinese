#!/usr/bin/env python3
"""Build the prompt that asks GPT whether the naturalness reviewer's rewordings change any meaning.

usage: python3 dev/inbox/si8/review/make_equivalence_prompt.py
Writes dev/prompts/si8-equivalence-v10.md.

The naturalness reviewer (Gemini) proposed a rewording for each final sentence and called each one
equivalent (review/naturalness-v9.yaml). A reviewer does not approve its own proposal, so the claim of
equivalence goes to the semantic reviewer (GPT), which sees the two wordings of each sentence in their
paragraphs and nothing else: no scores, no run results, and not who wrote which.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
_spec = importlib.util.spec_from_file_location("build", HERE.parent / "cand" / "build.py")
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)

PAIRS = [("E1", "E1r", "E1n"), ("E2", "E2r", "E2n"), ("E3d", "E3dr", "E3dn"), ("E5", "E5r", "E5n")]


def para(text: str, needle: str) -> str:
    hits = [ln for ln in text.splitlines() if needle in ln]
    assert len(hits) == 1, (needle, len(hits))
    return hits[0]


def main() -> None:
    a_text = (HERE.parent / "cand" / "v6n" / "SKILL.md").read_text(encoding="utf-8")
    b_text = (HERE.parent / "cand" / "v10" / "SKILL.md").read_text(encoding="utf-8")
    parts = []
    for label, a, b in PAIRS:
        new_a, new_b = build.EDITS[a][1], build.EDITS[b][1]
        parts.append(f"### {label}\n\n写法 A 所在段落：\n\n> {para(a_text, new_a)}\n\n"
                     f"写法 B 所在段落：\n\n> {para(b_text, new_b)}\n\n"
                     f"本处要比较的文字，A：\n\n> {new_a}\n\nB：\n\n> {new_b}\n")
    material = "\n".join(parts)
    ids = "、".join(p[0] for p in PAIRS)
    prompt = f"""# si8 — 两种写法是否等义（v10）

你是受控技术中文（CTC）项目的**语义不变量审阅者**。下面有 {len(PAIRS)} 处条文（{ids}），每处给出同一段落的两种写法 A 与 B，并在段落之后单独列出本处要比较的那段文字（E1 与 E5 在同一段落，各比较各自列出的那段）。你的职责只有一项：判断执行者按 B 行事与按 A 行事，是否会在某个输入上做出不同的事。

你不负责评价哪种写法更通顺，不负责评价这条规则本身是否合理，也不提出新的措辞。你需要的材料都在本提示词里。不要读文件。

## 材料

这些段落来自一份指导模型写作、改写、翻译、审阅中文技术文本的技能说明。「待确认」是输出里列出需要向调用方确认的事项的一节。

{material}
## 任务

对 {ids} 逐处比较 A 与 B：

1. 规范级别（必须／应／可以，或陈述句的约束力）是否不同。
2. 触发条件与适用范围是否不同（哪些输入落入这句话，哪些不落入）。
3. 要求或禁止的行为是否不同。
4. 括号里的列举在两种写法下的性质是否不同（举例，还是穷尽列举）。
5. 代词或指称（如「二者」「该步」「此类」「这两条规则」）在两种写法下所指是否不同。

只有在你能写出一个具体输入（中文技术文本，带任务与模式），并说明执行者按 A 与按 B 会做出不同的事时，才判为不等义。仅仅是措辞、语序、虚词不同，或「理论上可以有另一种读法」，不算不等义。

## 输出

只输出下面格式的 YAML，不要其他文字：

```yaml
items:
  - id: E1
    verdict: equivalent | not_equivalent
    differences:            # 逐条写出 A 与 B 在上述五项上的差别；没有就写 []
      - ""
    distinguishing_input:   # verdict 为 not_equivalent 时必填；否则写 null
      task: ""
      mode: ""
      source: ""
      under_a: ""
      under_b: ""
    note: ""                # 可选：不构成不等义、但值得记录的差别
```
"""
    out = ROOT / "dev" / "prompts" / "si8-equivalence-v10.md"
    out.write_text(prompt, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(prompt)} chars)")


if __name__ == "__main__":
    main()
