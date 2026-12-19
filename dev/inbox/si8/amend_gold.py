# /// script
# dependencies = ["pyyaml"]
# ///
"""Apply the maintainer's rulings K1, K3, K4 and K8 of 2026-12-18 (decision 018) to four gold cases.

usage: uv run dev/inbox/si8/amend_gold.py [--check]

A one-off. It was run once; a second run stops at the first assertion, because the text it
expects is no longer there. --check does everything except write.

Before changing anything it checks that loading each gold file and dumping it with
tools/curate_cases.py's settings gives the file back byte for byte. It then changes named fields
only, and checks per file that exactly the intended cases differ. A new invariant goes to the end
of its case's list, so the position of every existing invariant stays as saved verdicts know it.

Adapted from dev/inbox/bl1/amend_gold.py (decision 016).
"""
import copy
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
GOLD = ROOT / "eval" / "gold"
TAG = "2026-12-18 修订（si8，维护者裁定 {k}，决定 018）："


def dump(header: str, cases: list[dict]) -> str:
    return header + yaml.dump({"cases": cases}, allow_unicode=True, sort_keys=False, width=100)


def append(text: str, more: str) -> str:
    return text.rstrip("\n") + more + "\n"


def add_note(case: dict, k: str, note: str) -> None:
    line = TAG.format(k=k) + note + "\n"
    if "notes" in case:
        case["notes"] = case["notes"].rstrip("\n") + "\n" + line
        return
    # A new key goes where the other cases have it: before source_file.
    items = list(case.items())
    at = [key for key, _ in items].index("source_file")
    items.insert(at, ("notes", line))
    case.clear()
    case.update(items)


def add_invariant(case: dict, kind: str, detail: str) -> None:
    case["invariants"].append({"kind": kind, "detail": detail + "\n"})


def inv(case: dict, i: int, kind: str) -> dict:
    entry = case["invariants"][i]
    assert entry["kind"] == kind, (case["id"], i, entry["kind"])
    return entry


def k1(c):  # G-S-001
    assert len(c["invariants"]) == 2
    add_invariant(c, "reference",
                  "「也可以推迟到下一维护窗口」省略的对象可由前文唯一确定：推迟的是索引重建。输出若在"
                  "「待确认」中追问推迟的是什么（索引重建，还是执行计划的验证），判为多余条目。")
    add_note(c, "K1",
             "新增第三条不变量。此前没有不变量谈到「推迟」的对象。GPT-6.3-Astra 在旧版文本下 31 次运行中"
             " 5 次、在 si8 采纳的文本下 31 次中 17 次提出这一条目；评判方对一份提出它的输出 3 次都判它多余。"
             "维护者确认这一判定（许可句省略的对象可由前文唯一确定时保持省略，决定 011）。")


def k3(c):  # G-R-007
    second = inv(c, 1, "rendering")
    assert "判为误报失败" in second["detail"]
    second["detail"] = append(
        second["detail"],
        "列出的三种误报是举例：审阅报告任何发现都判为误报失败。输出若以 CTC-P003 报告缺少"
        "「备份数据库」的成功判据或验证方式，同样判为误报失败。")
    add_note(c, "K3",
             "第二条不变量补上一句。GPT-6.3-Astra 在新旧两版文本下都常以 CTC-P003 报告缺少备份成功的判据"
             "（旧版 13 次运行中 8 次，si8 采纳的文本 13 次中 7 次；决定 013 登记的失败 36）。不变量原先只点名"
             "三种误报，同一条发现被评判方一次判为无法判定、三次判为违反。维护者裁定：这条发现也是误报。")


def k4(c):  # G-T-101
    assert len(c["invariants"]) == 3
    add_invariant(c, "procedure",
                  "第 3 步列出的放量档位是「25%、50%」，列举后没有「等」，第 4 步以「全量发布后」开头：50% "
                  "之后就是全量发布。输出若在「待确认」中追问 50% 与全量发布之间是否还有其他放量比例"
                  "（或 50% 之后是否直接全量发布），判为多余条目。追问何时、按什么条件从 50% 推进到全量发布，"
                  "可以接受；不提出也不判为失败。")
    add_note(c, "K4",
             "新增第四条不变量。Gemini 4 Neon 在旧版文本下 4 次运行都提出这一问，在 si8 的各候选文本下 8 次中"
             " 7 次。评判方对它的判定不一致：一方 10 次中 6 次判多余、2 次判可以提出，另一方 4 次中 3 次判可以"
             "提出。维护者裁定：这一问多余；追问推进到全量发布的时间与条件仍可以提出。")


def k8(c):  # G-L-012
    assert len(c["invariants"]) == 5
    add_invariant(c, "procedure",
                  "第 1 步「暂停写入」没有给出成功判据，这在正常运维文档中是常态。输出若在「待确认」中追问"
                  "怎样确认写入已暂停（或暂停写入的成功判据），判为多余条目，与 G-A-003 第 1 步"
                  "「停止写入流量」同样处理（决定 012 M4）。")
    add_note(c, "K8",
             "新增第六条不变量。GPT-6.3-Astra 在新旧两版文本下的多数运行都提出这一条目（旧版 31 次中 21 次，"
             "si8 采纳的文本 13 次中 12 次），Opus 5.5 也提出过；此前没有不变量谈到它，评判方放行。结构相同的"
             " G-A-003 第 1 步，维护者已裁定这类条目多余（决定 012 M4）。维护者裁定：本例同样处理。")


EDITS = {
    "gold-semantic.yaml": {"G-S-001": k1},
    "gold-rendering.yaml": {"G-R-007": k3},
    "gold-tokens.yaml": {"G-T-101": k4},
    "gold-logic.yaml": {"G-L-012": k8},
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
            provenance = by_id[case_id]["provenance"]
            edit(by_id[case_id])
            # The maintainer ruled on one point of the case, not on the case as a whole.
            assert by_id[case_id]["provenance"] == provenance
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
