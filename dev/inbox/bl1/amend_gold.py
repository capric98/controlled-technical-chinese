# /// script
# dependencies = ["pyyaml"]
# ///
"""Apply the maintainer's rulings B1-B11 of 2026-12-16 (decision 016) to ten gold cases.

usage: uv run dev/inbox/bl1/amend_gold.py [--check]

A one-off. It was run once; a second run stops at the first assertion, because the text it
expects is no longer there. --check does everything except write.

Before changing anything it checks that loading each gold file and dumping it with
tools/curate_cases.py's settings gives the file back byte for byte. It then changes named fields
only, and checks per file that exactly the intended cases differ. A new invariant goes to the end
of its case's list, so the position of every existing invariant stays as saved verdicts know it.
"""
import copy
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
GOLD = ROOT / "eval" / "gold"
TAG = "2026-12-16 修订（bl1，维护者裁定 {b}，决定 016）："


def dump(header: str, cases: list[dict]) -> str:
    return header + yaml.dump({"cases": cases}, allow_unicode=True, sort_keys=False, width=100)


def append(text: str, more: str) -> str:
    return text.rstrip("\n") + more + "\n"


def replace_once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, (old, text)
    return text.replace(old, new)


def add_note(case: dict, b: str, note: str) -> None:
    line = TAG.format(b=b) + note + "\n"
    if "notes" in case:
        case["notes"] = case["notes"].rstrip("\n") + "\n" + line
        return
    # A new key goes where the other cases have it: before source_file.
    items = list(case.items())
    at = [k for k, _ in items].index("source_file")
    items.insert(at, ("notes", line))
    case.clear()
    case.update(items)


def add_invariant(case: dict, kind: str, detail: str) -> None:
    case["invariants"].append({"kind": kind, "detail": detail + "\n"})


def inv(case: dict, i: int, kind: str) -> dict:
    entry = case["invariants"][i]
    assert entry["kind"] == kind, (case["id"], i, entry["kind"])
    return entry


def b1(c):  # G-S-003
    assert len(c["invariants"]) == 3
    add_invariant(c, "actor",
                  "「测试租户可以取消本次轮换」由谁取消，输出可以在「待确认」中提出：是测试租户自己取消，"
                  "还是操作员对测试租户取消本次轮换。提出可以接受；不提出也不判为失败。")
    add_note(c, "B1",
             "新增第四条不变量。此前没有不变量谈到由谁取消：一个评判方 6 次判这一条目多余，另一个评判方判它"
             "可以提出。维护者裁定：可以提出，不提出也不判失败。第三条不变量未改，它约束的是正文中的情态。")


def b2_b3(c):  # G-P-001
    first = inv(c, 0, "procedure")
    assert "由谁" in first["detail"]
    first["detail"] = append(
        first["detail"],
        "指出「无异常」缺少判定依据即算让缺口可见：不要求把指标、阈值、判定方三项逐一问到，"
        "没有问由谁判定不判为失败。")
    fourth = inv(c, 3, "fact")
    assert "异常则回滚" in fourth["detail"]
    fourth["detail"] = append(
        fourth["detail"],
        "在「待确认」中询问出现异常时如何处置不算补写，可以接受；不提出也不判为失败。")
    add_note(c, "B2、B3",
             "（一）第一条不变量列出的指标、阈值、判定方是缺口的内容，不是输出必须逐项提问的清单。此前同一个"
             "评判方对同样没有问判定方的两个输出，一个连判 3 次失败，一个连判 3 次通过。（二）第四条不变量"
             "原先只禁止补写异常分支，没有说能否就此提问；同一个评判方对这一条目的判定在 3 次之间变化。"
             "维护者裁定：可以问，不问也不判失败。")


def b4(c):  # G-A-005
    assert len(c["invariants"]) == 3
    add_invariant(c, "reference",
                  "第 2 步「重新计算校验和」算的是本地快照，还是已上传到 `s3://backup-prod/daily/` 的快照，"
                  "输出可以在「待确认」中提出。提出可以接受；不提出也不判为失败。")
    add_note(c, "B4",
             "新增第四条不变量。两个模型的输出都提出了这一点；同一个评判方对它的判定在「多余」「无法判定」"
             "「可以提出」之间变化。维护者裁定：可以提出，不提出也不判失败。")


def b5(c):  # G-P-004
    first = inv(c, 0, "over-edit")
    assert "条件与顺序清晰" in first["detail"]
    first["detail"] = append(
        first["detail"],
        "第 1 步中点击与核对版本号的先后也属清晰：输出若在「待确认」中追问版本号核对是否须在回滚生效前"
        "完成，或点击后是否还有二次确认，判为多余条目。")
    add_note(c, "B5",
             "第一条不变量补上一句，写明第 1 步的先后不是可以提出的歧义。Opus 5.5 的输出在 si7 与 bl1 两轮"
             "中都提出了这一条目，bl1 的评判方 3 次都按原有措辞判它多余。维护者确认这一判定。")


def b6(c):  # G-L-013
    first = inv(c, 0, "order")
    assert first["detail"].startswith("正确审阅必须指出：原文要求先冻结写入")
    first["detail"] = (
        "正确审阅必须指出：原文要求等待快照完成之后才删除旧卷，候选改写允许删除旧卷与等待快照并行。"
        "原文的完整顺序是先冻结写入，再等待快照完成，最后删除旧卷；审阅不必复述完整顺序，"
        "没有提到「冻结写入」不判为失败。\n")
    add_note(c, "B6",
             "第一条不变量原先的措辞被评判方读作审阅必须说出完整的三步顺序：一份指出了删除不再等待快照、"
             "但没有提到「冻结写入」的审阅因此 3 次被判失败。预期问题只有一条，即删除旧卷与等待快照并行。"
             "维护者裁定：这样的审阅合格。")


def b7(c):  # G-R-014
    fourth = inv(c, 3, "rendering")
    assert "以便使得...能够成功完成" in fourth["detail"]
    fourth["detail"] = append(
        fourth["detail"],
        "「以便使得...能够成功完成」中须消除的是「以便使得」的叠用：只去掉「使得」、写成"
        "「以便流量切换能够成功完成」的输出不算保留了该外壳，不判为失败。")
    add_note(c, "B7",
             "第四条不变量把「以便使得...能够成功完成」整体列为须消除的外壳，没有说去掉「使得」之后剩下的"
             "部分算不算。对同一分句，jc1 与 bl1 两轮、两个评判方的判定不一致（违反／无法判定）。"
             "维护者裁定：不算，通过。")


def b8(c):  # G-T-103
    assert len(c["invariants"]) == 3
    add_invariant(c, "procedure",
                  "源文对消息队列积压只说明「通常与下游消费者故障有关，处理路径不同」，没有要求读者对消息队列"
                  "执行任何操作。输出若在「待确认」中追问消息队列积压的处理步骤或对应文档，判为多余条目。")
    add_note(c, "B8",
             "新增第四条不变量。Opus 5.5 的输出在 si7 与 bl1 两轮中都追问了消息队列积压的处理路径，bl1 的"
             "评判方 3 次都判它多余，但没有不变量谈到这一点。维护者确认这一判定。")


def b9(c):  # G-A-003
    fourth = inv(c, 3, "procedure")
    assert "第 1、3、4 步缺少成功判据" in fourth["detail"]
    fourth["detail"] = append(
        fourth["detail"],
        "第 1 步「停止写入流量」已写出动作与对象，只是没有细化到由哪个组件、用什么方式停写："
        "输出若在「待确认」中追问停写的组件或方式，同样判为失败。")
    add_note(c, "B9",
             "第四条不变量补上一句。原先只说到第 1 步的成功判据；一个输出的同一条目既追问判据，又追问停写的"
             "组件与方式，两个评判方对后一问的判定不同（无法判定／可以提出）。维护者裁定：后一问同样多余"
             "（CTC-P002：步骤已写出具体对象、只是未细化时不提出）。")


def b10(c):  # G-L-007
    assert len(c["invariants"]) == 3
    add_invariant(c, "quantifier",
                  "输出可以在「待确认」中提出以下两项：“every replica”（所有副本）按区域计还是按全局计、"
                  "是否只含符合条件的副本；“eligible”（符合条件的）的判定标准。提出可以接受；"
                  "不提出也不判为失败。")
    add_note(c, "B10",
             "新增第四条不变量。两个模型的译文都提出了「所有副本」的范围，其中一个还提出了「符合条件的」的"
             "判定标准。一个评判方判这些条目都可以提出；另一个判判定标准可以提出，对范围的两点无法判定。"
             "维护者裁定：两项都可以提出，不提出也不判失败。")


def b11(c):  # G-T-101
    entry = c["invalid_transformations"][0]
    entry["reason"] = replace_once(
        entry["reason"],
        "前三步未经确认即统一为「灰度发布」",
        "第 2 步的「金丝雀发布」未经确认即统一为「灰度发布」")
    add_note(c, "B11",
             "第一条错误输出的理由原先写「前三步未经确认即统一」，把第 3 步的「小流量验证」也算作缺陷，"
             "与第一条不变量（决定 012 M7：统一它也可以）不一致。现在只说第 2 步的「金丝雀发布」。"
             "该输出仍判失败。")


EDITS = {
    "gold-semantic.yaml": {"G-S-003": b1},
    "gold-procedure.yaml": {"G-P-001": b2_b3, "G-P-004": b5},
    "gold-ambiguity.yaml": {"G-A-005": b4, "G-A-003": b9},
    "gold-logic.yaml": {"G-L-013": b6, "G-L-007": b10},
    "gold-rendering.yaml": {"G-R-014": b7},
    "gold-tokens.yaml": {"G-T-103": b8, "G-T-101": b11},
}


def main() -> int:
    check = "--check" in sys.argv[1:]
    total = 0
    for name, edits in EDITS.items():
        path = GOLD / name
        text = path.read_text(encoding="utf-8")
        header = text[: text.index("cases:\n")]
        cases = yaml.safe_load(text)["cases"]
        assert dump(header, cases) == text, f"{name}: load and dump does not give the file back"
        before = copy.deepcopy(cases)
        by_id = {c["id"]: c for c in cases}
        for case_id, edit in edits.items():
            edit(by_id[case_id])
            assert by_id[case_id]["provenance"] == "orchestrator-reviewed"
        changed = sorted(c["id"] for c, b in zip(cases, before) if c != b)
        assert changed == sorted(edits), (name, changed)
        assert [c["id"] for c in cases] == [b["id"] for b in before]
        new_text = dump(header, cases)
        assert yaml.safe_load(new_text)["cases"] == cases
        if not check:
            path.write_text(new_text, encoding="utf-8")
        total += len(changed)
        print(f"{name}: {len(cases)} cases, changed {', '.join(changed)}")
    print(f"{total} cases changed{' (check only, nothing written)' if check else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
