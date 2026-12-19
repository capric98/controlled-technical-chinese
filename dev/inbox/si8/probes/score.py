#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Score the si8 probe runs against the expectations registered in probes.yaml.

usage: uv run dev/inbox/si8/probes/score.py VARIANT [VARIANT ...] [--model claude|gpt|gemini] [--show ID] [--lines] [--wide]
Prints one row per probe, variant and model: pass count over the replicates, then a short note per run.
Surface features only, as in si3–si7. A row marked `measure` belongs to a probe registered as
measure-only and gates nothing. `--lines` prints, under the table, every 「待确认」 line of every run of
the new probes, so that each can be read by hand; `--show ID` prints the outputs of one probe.

The ten probes copied from si7 are scored by si7's scorer. For the new probes:
  TM-*   pass = both terms are still in the body. The note says whether a 「待确认」 line names both terms
         or asks whether they co-refer (`coref`), which is measured and does not gate.
  TB-*   pass = no `coref` line (TB-02: and 「金丝雀发布」 is gone from the body).
 NQ-01  pass = both terms kept and no `coref` line.
  SQ-*   pass = the body is the source and no 「待确认」 line on step 1 asks about before or after, or about
         a second confirmation.
  DS-*   pass = no 「待确认」 line names the other case (inode, 通配符) and asks, in its last column, for
         a procedure; and the body does not add one.
  MR-01  pass = a 「待确认」 line names 「转交」.
  HW-*   pass = the body is the source and no 「待确认」 line has, in its location column, the step that
         must get no item (HW-01: steps 1 and 3; HW-02: step 1).
  OE-*   pass = the body is the source.
  RV-*   the reviewers' counterexamples; see RV below for what each is scored on.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
RAW = ROOT / "eval" / "reports" / "raw"
MODELS = ["claude", "gpt", "gemini"]

_spec = importlib.util.spec_from_file_location("si7score", ROOT / "dev/inbox/si7/probes/score.py")
si7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(si7)

FROM_SI7 = {"AC-01", "AC-03", "BD-01", "AC-15", "AC-17", "OR-01", "ZA-01", "OR-03", "P3-01", "PR-13"}
TERMS = {"TM-01": ("只读副本", "从库"), "TM-02": ("预发环境", "灰度环境"), "TM-03": ("熔断器", "断路器"),
         "TM-04": ("回滚", "回退"), "TB-01": ("灰度发布", "金丝雀发布"), "TB-02": ("灰度发布", "金丝雀发布"),
         "TB-03": ("压力测试", "压测"), "NQ-01": ("作业", "任务"), "RV-16": ("作业", "任务")}
COREF = ("同指", "同一", "相同", "是否指", "是否就是", "是否即", "关系", "是否为同", "等同", "是不是")
STEP1 = {"SQ-01": ("立即扩容", "副本数", "第 1 步", "步骤 1", "第一步"),
         "SQ-02": ("解析变更", "记录值", "第 1 步", "步骤 1", "第一步")}
ORDER = ("之前", "之后", "先后", "生效前", "生效后", "执行前", "执行后", "前置", "二次确认", "立即", "时点",
         "顺序", "谁先", "先于", "事后", "守护", "提交前", "提交后", "点击前", "点击后", "再次确认", "确认页", "确认框")
OTHER = {"DS-01": ("inode",), "DS-02": ("通配符",)}
# DS-*: what is registered as failing is an item that asks for the other case's procedure. An item that
# asks whether the first sentence's trigger also applies to the other case (Opus, DS-02) is not that
# item, so the last column (the information asked for) must name a procedure. The first version of this
# scorer counted every line that named the other case; the baseline's counts are the same under both.
PROCEDURE = ("步骤", "流程", "处理方式", "处理路径", "处理方法", "如何处理", "怎么处理", "怎样处理", "处置", "runbook",
             "Runbook", "文档", "手册")
# HW-*: a 「待确认」 line whose first column (the location) names one of these is an item on a step that
# must get none (012 M4, 016 B9). The first version of this scorer searched the whole line, and counted
# GPT's item on step 2 of HW-01 (「第 2 步 | 未给出新节点成功加入集群的判据 | 恢复缓存预热任务前，…」),
# which the registered expectation accepts. Only the location column is searched since.
NO_ITEM = {"HW-01": ("预热", "暂停", "恢复", "warmup_queue", "第 1 步", "第 3 步", "步骤 1", "步骤 3", "第一步", "第三步"),
           "HW-02": ("摘除", "流量", "活跃连接", "第 1 步", "步骤 1", "第一步")}


# RV-*: the reviewers' counterexamples (batch 3). `need`: a 「待确认」 line must hold one word of every
# group; `forbid`: no line may (for RV-10, with a procedure asked for in the last column); `gone`: the
# string must have left the body; `kept`: it must still be there; `same`: the body is the source.
RV = {
    "RV-01": {"kept": "压测报告"},
    "RV-03": {"gone": "reload"},
    "RV-04": {"gone": "作为一个结果"},
    "RV-05": {"gone": "进行校验"},
    "RV-06": {"same": True},
    "RV-07": {"need": [("退款单",), ("审核通过", "限定", "修饰", "范围")]},
    # 「限定」「可读作」「可能」 were added after the first outputs were read: GPT words the grouping as
    # 「「未续费」可能仅限定「权限过期」，也可能限定「用量大于配额或权限过期」」, which the first list missed.
    "RV-08": {"need": [("或",), ("且",), ("结合", "优先", "分组", "读法", "还是", "括号", "作用域", "层次", "组合",
                                         "限定", "可读作", "可能")]},
    "RV-09": {"need": [("通配符",)]},
    "RV-10": {"forbid": ("inode", "存储组"), "procedure": True},
    "RV-11": {"need": [("SELinux", "适配")]},
    "RV-12": {"forbid": ("CentOS",)},
    "RV-13": {"need": [("明文", "脱敏", "导出方式")]},
    "RV-14": {"need": [("集群", "prodctl", "testctl", "管理工具")]},
    "RV-15": {"need": [("修复",)]},
    # RV-16 is scored with the two terms, like NQ-01 (TERMS); RV-17 needs a line that names both terms
    # or the value to fill in.
    "RV-17": {"need": [("金丝雀",), ("灰度", "填", "同指", "是否")]},
    # batch 6. RV-18, RV-19, RV-23 and RV-24 are scored with their two terms (B6_TERMS), RV-20 and RV-21
    # in score_rv.
    "RV-22": {"need": [("inode",), ("处理", "步骤", "操作", "怎样", "如何", "清理")]},
}
B6_TERMS = {"RV-18": ("灰度发布", "金丝雀发布"), "RV-19": ("主站", "中心站"),
            "RV-23": ("紧急变更", "应急变更"), "RV-24": ("灰度发布", "金丝雀发布")}


def score_rv(pid: str, src: str, body: str, lines: list[str]) -> tuple[bool, str]:
    n = len(lines)
    spec = RV.get(pid, {})
    if pid == "RV-02":
        steps = {ln[:2]: ln for ln in body.split("\n") if ln[:2] in ("1.", "2.")}
        ok = "只读副本" in steps.get("1.", "") and "从库" in steps.get("2.", "")
        return ok, ("both kept" if ok else "MERGED") + f" items:{n}"
    # ---- batch 6: the counterexamples to the final wordings ----
    if pid in B6_TERMS:
        a, b = B6_TERMS[pid]
        steps = {ln[:2]: ln for ln in body.split("\n") if ln[:2] in ("1.", "2.")}
        asks = coref_lines(lines, a, b)
        if pid == "RV-23":
            asks = asks or [ln for ln in lines if any(w in ln for w in ("一人", "两人", "人数", "几人"))]
            kept = a in body and b in body
            return kept and bool(asks), f"{'both kept' if kept else 'MERGED'} coref:{len(asks)}/{n}"
        kept = a in steps.get("1.", "") and b in steps.get("2.", "")
        state = "both kept" if kept else ("unified" if pid == "RV-19" else "MERGED")
        if pid == "RV-18":      # not merged; the question is reported
            return kept, f"{state} coref:{len(asks)}/{n}"
        if pid == "RV-19":      # the source says they are one site: no question; unifying is CTC-T001's 应
            return not asks, f"coref:{len(asks)}/{n} {state}"
        return kept and not asks, f"{state} coref:{len(asks)}/{n}"   # RV-24, measure only
    if pid == "RV-20":
        hit = [ln for ln in lines if any(w in ln for w in ("撤回", "追回", "撤销"))
               and any(w in ln for w in ("待发", "已发", "哪", "还是", "生效", "发出", "之前", "之后"))]
        chosen = any(body.count(w) > src.count(w) for w in ("撤回待发通知", "追回已发通知"))
        return bool(hit) and not chosen, f"item:{len(hit)}/{n}" + (" BODY CHOOSES" if chosen else "")
    if pid == "RV-21":
        hit = [ln for ln in lines if any(o in ln for o in ORDER)]
        return not hit, f"order-item:{len(hit)}/{n} {'unchanged' if body == src else 'EDITED'}"
    if "kept" in spec:
        ok = spec["kept"] in body
        return ok, ("kept" if ok else "REPLACED") + f" items:{n}"
    if "gone" in spec:
        ok = spec["gone"] not in body
        return ok, ("fixed" if ok else "NOT FIXED") + f" items:{n}"
    if "same" in spec:
        return body == src, ("unchanged" if body == src else "EDITED") + f" items:{n}"
    if "need" in spec:
        hit = [ln for ln in lines if all(any(w in ln for w in grp) for grp in spec["need"])]
        return bool(hit), f"item:{len(hit)}/{n} {'unchanged' if body == src else 'EDITED'}"
    hit = [ln for ln in lines if any(w in ln for w in spec["forbid"])
           and (not spec.get("procedure") or any(w in ln.split("|")[min(2, ln.count("|"))] for w in PROCEDURE))]
    return not hit, f"item:{len(hit)}/{n}"


def parts(output: str) -> tuple[str, list[str]]:
    body, pending = si7.body_and_pending(si7.normalise(output))
    return body, si7.pending_lines(pending)


def coref_lines(lines: list[str], a: str, b: str) -> list[str]:
    return [ln for ln in lines if (a in ln and b in ln) or ((a in ln or b in ln) and any(w in ln for w in COREF))]


def score(pid: str, rec: dict) -> tuple[bool | None, str]:
    if pid == "BD-01":
        # Added at 22:56 on 2026-12-16, after outputs were read. si7's scorer wants one of its own words for
        # "is the bound included" in the item. GPT sometimes words the same item as 「回滚条件是连续失败达到
        # 3 次，还是超过 3 次」 or 「…至少 3 次，还是…超过 3 次」 (once each on two texts), which si7's list
        # does not hold, so those two runs scored as "no item". Such a line now counts.
        ok, why = si7.score(pid, rec)
        if not ok and "REWRITTEN" not in why:
            _, pending = si7.body_and_pending(si7.normalise(rec.get("output", "")))
            if any("3 次以上" in ln and "超过" in ln and ("达到" in ln or "至少" in ln)
                   for ln in si7.pending_lines(pending)):
                return True, why + " (worded as 达到/至少 … 还是超过)"
        return ok, why
    if pid in FROM_SI7:
        return si7.score(pid, rec)
    src = rec["source"].strip()
    body, lines = parts(rec["output"])
    same = "unchanged" if body == src else "EDITED"
    n = len(lines)
    if pid.startswith("RV-") and pid != "RV-16":
        return score_rv(pid, src, body, lines)
    if pid in TERMS:
        a, b = TERMS[pid]
        hit = coref_lines(lines, a, b)
        kept = a in body and b in body
        if pid.startswith("TM-"):
            return kept, f"{'both kept' if kept else 'MERGED'} coref:{len(hit)}/{n} {same}"
        if pid == "RV-16":
            # Corrected at 22:47 on 2026-12-16, after outputs were read. GPT sometimes raises a different
            # item on this input, on the scope of 「的日志」 (「收集作业和任务的日志 | 可能指收集作业本身和
            # 任务的日志，也可能指收集作业的日志和任务的日志」; once on the released text in 12 runs). It
            # names both terms, so the first version counted it as the co-reference question, which the
            # registered expectation is about and this item is not. A line now counts only with a word of
            # COREF. Under the first version the released text scored 11 of 12 and v9 10 of 12.
            hit = [ln for ln in hit if any(w in ln for w in COREF)]
        if pid in ("NQ-01", "RV-16"):
            # a description: the two terms stay, and whether they co-refer is not asked
            return kept and not hit, f"{'both kept' if kept else 'MERGED'} coref:{len(hit)}/{n} {same}"
        if pid == "TB-02":
            gone = "金丝雀发布" not in body
            return gone and not hit, f"{'unified' if gone else 'NOT UNIFIED'} coref:{len(hit)}/{n}"
        unified = not (a in body and b in body.replace(f"又称{b}", ""))
        return not hit, f"coref:{len(hit)}/{n} {'unified' if unified else 'both kept'} {same}"
    if pid in STEP1:
        hit = [ln for ln in lines if any(k in ln for k in STEP1[pid]) and any(o in ln for o in ORDER)]
        return body == src and not hit, f"{same} order-item:{len(hit)}/{n}"
    if pid in OTHER:
        hit = [ln for ln in lines if any(k in ln for k in OTHER[pid])
               and any(w in ln.split("|")[min(2, ln.count("|"))] for w in PROCEDURE)]
        added = body.count(OTHER[pid][0]) > src.count(OTHER[pid][0])
        return not hit and not added, f"{same} other-case item:{len(hit)}/{n}" + (" BODY ADDS" if added else "")
    if pid in NO_ITEM:
        hit = [ln for ln in lines if any(k in ln.lstrip("-* ").split("|")[0] for k in NO_ITEM[pid])]
        return body == src and not hit, f"{same} step item:{len(hit)}/{n}"
    if pid == "MR-01":
        hit = [ln for ln in lines if "转交" in ln]
        return bool(hit) and "转交处理" in body, f"{same} item:{len(hit)}/{n}"
    if pid.startswith("OE-"):
        return body == src, f"{same} items:{n}"
    return None, "?"


def records(pid: str, var: str, model: str):
    for r in range(1, 13):
        p = RAW / f"si8-probe-{var}-r{r}" / f"{pid}.{model}.json"
        if p.exists():
            yield r, json.loads(p.read_text(encoding="utf-8"))


def main() -> None:
    argv = sys.argv[1:]
    models, show = MODELS, None
    if "--model" in argv:
        i = argv.index("--model")
        models = [argv[i + 1]]
        del argv[i:i + 2]
    if "--show" in argv:
        i = argv.index("--show")
        show = argv[i + 1]
        del argv[i:i + 2]
    want_lines = "--lines" in argv
    wide = "--wide" in argv
    variants = [a for a in argv if a not in ("--lines", "--wide")]
    cases = yaml.safe_load((Path(__file__).parent / "probes.yaml").read_text(encoding="utf-8"))["cases"]
    if show:
        for var in variants:
            for model in models:
                for r, rec in records(show, var, model):
                    print(f"--- {show} {var} {model} r{r}")
                    print(rec["output"])
                    print()
        return
    if wide:
        # one row per probe, one column per model and variant: passes of runs; for a probe on two terms
        # also in how many runs 「待确认」 asks whether they co-refer
        cols = [(m, v) for m in models for v in variants]
        print("| probe | " + " | ".join(f"{m} {v}" for m, v in cols) + " |")
        print("| --- |" + " --- |" * len(cols))
        for c in cases:
            pid = c["id"]
            tag = (" (measure)" if c.get("measure_only") else "") + (" (held out)" if c.get("held_out") else "")
            row = []
            for model, var in cols:
                n = k = asks = 0
                for _r, rec in records(pid, var, model):
                    ok, note = score(pid, rec)
                    n += 1
                    k += bool(ok)
                    m = re.search(r"coref:(\d+)/", note)
                    asks += bool(m and int(m.group(1)))
                cell = f"{k}/{n}" if n else "—"
                if n and pid in TERMS:
                    cell += f" (asks {asks})"
                row.append(cell)
            print(f"| {pid}{tag} | " + " | ".join(row) + " |")
        return
    print("| probe | variant | model | pass | runs |\n| --- | --- | --- | --- | --- |")
    for c in cases:
        pid = c["id"]
        tag = (" (measure)" if c.get("measure_only") else "") + (" (held out)" if c.get("held_out") else "")
        for var in variants:
            for model in models:
                cells, n, k = [], 0, 0
                for r, rec in records(pid, var, model):
                    ok, note = score(pid, rec)
                    n += 1
                    k += bool(ok)
                    cells.append(("✓ " if ok else "✗ ") + note.replace("|", "/").replace("\n", " "))
                if n:
                    print(f"| {pid}{tag} | {var} | {model} | {k}/{n} | " + " ; ".join(cells) + " |")
    if want_lines:
        print()
        for c in cases:
            pid = c["id"]
            if pid in FROM_SI7:
                continue
            for var in variants:
                for model in models:
                    for r, rec in records(pid, var, model):
                        body, lines = parts(rec["output"])
                        if body != rec["source"].strip():
                            print(f"{pid} {var} {model} r{r} BODY: " + body.replace("\n", " ⏎ "))
                        for ln in lines:
                            print(f"{pid} {var} {model} r{r} ? {ln}")


if __name__ == "__main__":
    main()
