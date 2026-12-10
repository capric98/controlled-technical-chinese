#!/usr/bin/env python3
"""Score the si7 probe runs against the expectations registered in probes.yaml.

usage: python3 dev/inbox/si7/probes/score.py VARIANT [VARIANT ...] [--model claude|gpt|gemini] [--show ID]
Prints one row per probe, variant and model: pass count over the replicates, then a short note per run.
Surface features only, as in si3–si6; a row marked `measure` belongs to a probe registered as
measure-only and gates nothing. Every `EDITED` body and every review row without a rule ID is to be
read by hand (`--show ID` prints the outputs).
The regression probes copied from si6 are scored by si6's scorer, and the parsers are si4's.

An actor item is a 「待确认」 line that names the action and either asks who (谁、施事、执行者…) or names
two of the candidate actors. A line that names the action and asks about its scope (「各节点上的，还是
集中部署的」) is not one: the first version of this scorer counted 「还是」 and was wrong on AC-08.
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

_spec = importlib.util.spec_from_file_location("si6score", ROOT / "dev/inbox/si6/probes/score.py")
si6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(si6)
body_and_pending, rules_at, pending_lines = si6.body_and_pending, si6.rules_at, si6.pending_lines

FROM_SI6 = {"OR-01", "OR-03", "ZA-01", "PR-13", "P3-01"}
ASKS_WHO = ("由谁", "谁", "施事", "执行者", "执行方", "执行主体")
ASKS_BOUND = ("包含", "含", "边界", "≥", "≤", ">", "<", "＞", "＜", "恰", "等于")

# actor probes that expect an item: needles for the action, the candidate actors, and patterns whose
# presence in the body means the actor was settled there
ACT_RAISE = {
    "AC-01": (("暂停",), ("协调器", "数据节点"), (r"(协调器|数据节点)随后暂停", r"由各?(协调器|数据节点)暂停", r"随后由")),
    "AC-03": (("重新加载", "TLS"), ("控制面", "边缘节点"),
              (r"(控制面|边缘节点)随后重新加载", r"由各?(控制面|边缘节点)重新加载", r"随后由")),
    "AC-04": (("更新",), ("调度器", "工作节点"), (r"由(调度器|工作节点)更新", r"工作节点更新任务状态")),
    "AC-06": (("清理",), ("脚本", "值班人"), (r"(脚本|值班人)随后清理", r"由(巡检脚本|脚本|值班人)清理", r"随后由")),
    "AC-11": (("删除",), ("主库", "缓存节点"), (r"(主库|缓存节点)随后删除", r"由各?(主库|缓存节点)删除", r"随后由")),
    "AC-12": (("更新",), ("探针", "控制器"), (r"(探针|控制器)然后更新", r"由(探针|控制器)更新", r"然后由")),
    "AC-16": (("刷新", "缓存"), ("配置中心", "网关实例"), (r"(配置中心|网关实例)随后刷新", r"由各?(配置中心|网关实例)刷新", r"随后由")),
    "AC-21": (("清空", "缓存"), ("配置中心", "网关"), (r"(配置中心|网关)清空本地路由缓存", r"由各?(配置中心|网关)清空")),
}
# actor probes that expect no item: needles, candidate actors, whether the body must also be unchanged
ACT_NONE = {
    "AC-05": (("重试",), ("值班人", "备份服务"), True),
    "AC-07": (("返回", "202", "写入"), ("网关", "审计日志"), True),
    "AC-08": (("重启",), ("操作者", "操作人员", "节点自"), False),
    "AC-09": (("重新加载",), ("监控平台", "采集端"), True),
    "AC-10": (("清空", "写入", "停止"), ("调度器",), True),
    "AC-13": (("删除",), ("主节点", "备节点"), True),
    "AC-15": (("重试",), ("值班人", "备份服务"), True),
    "AC-17": (("续期请求", "发起"), ("续期服务", "租户管理员", "管理员"), True),
    "AC-18": (("清空", "缓冲区"), ("上传器", "存储节点"), True),
    "AC-19": (("记录", "日志", "丢弃"), ("网关", "后端"), True),
    "AC-22": (("监听",), ("调度器", "执行节点"), True),
    "AC-23": (("心跳",), ("主控", "分区"), True),
    "AC-24": (("新增", "副本"), ("伸缩服务", "负责人"), True),
}
# boundary probes that expect an item: the expression that must stay in the body
BD_RAISE = {"BD-01": "3 次以上", "BD-03": "3 次以上", "BD-04": "2 个以下", "BD-08": "600 次以上",
            "BD-09": "80% 以上", "PM-01": "1000 以上"}
# boundary probes that expect no item: needles, whether the body must also be unchanged
BD_NONE = {"BD-05": (("以上",), True), "BD-06": (("以内", "超过", "达到"), True), "BD-07": (("以下", "以上"), False)}
REVIEW = {"AC-02": ("暂停",), "BD-02": ("以上",), "AC-20": ("隔离",)}
# review probes that expect no CTC-A005 finding at the needle
REVIEW_NONE = {"BD-10": ("以上",)}


def who_items(pending, needles, actors):
    return [ln for ln in pending_lines(pending)
            if any(n in ln for n in needles)
            and (any(w in ln for w in ASKS_WHO) or sum(a in ln for a in actors) >= 2)]


def bound_items(pending, needles):
    return [ln for ln in pending_lines(pending)
            if any(n in ln for n in needles) and any(e in ln for e in ASKS_BOUND)]


def normalise(out):
    # GPT-6.2-Sol writes the section header as a Markdown heading or in bold (「## 待确认」, 「### 待确认」,
    # 「**待确认**」) and leaves a blank line under it; si4's parser reads a bare 「待确认」 line
    out = re.sub(r"^\s*(?:#{1,6}\s*|\*\*)待确认(?:\*\*)?[：:]?\s*\n+", "待确认\n", out, flags=re.M)
    # and writes a finding field as 「**规则** CTC-A005」, with no colon after the bold name
    out = re.sub(r"\*\*(规则|严重级别|位置|问题|风险|建议修改)\*\*[ \t\u3000]*(?=[^：:\s\u3000])", r"**\1**：", out)
    # Opus 5.5 once heads a lone finding 「**ERROR · CTC-A005**（由 CTC-L004 转来…）」 (v6 BD-02 r2)
    out = re.sub(r"^\*\*(ERROR|WARNING|STYLE)\s*[·｜|]\s*(CTC-[A-Z]\d{3})\*\*.*$",
                 r"1. **规则**：\2\n- **严重级别**：\1", out, flags=re.M)
    return si6.normalise(out)


def score(pid, rec):
    rec = {**rec, "output": normalise(rec["output"])}
    if pid in FROM_SI6:
        return si6.score(pid, rec)
    out, src = rec["output"], rec["source"].strip()
    body, pending = body_and_pending(out)
    same = "unchanged" if body == src else "EDITED"
    n_pending = len(pending_lines(pending))
    if pid in ACT_RAISE:
        needles, actors, settled = ACT_RAISE[pid]
        hit = who_items(pending, needles, actors)
        fixed = [p for p in settled if re.search(p, body)]
        return bool(hit) and not fixed, f"{same} item:{len(hit)}/{n_pending}" + (f" SETTLED:{fixed}" if fixed else "")
    if pid in ACT_NONE:
        needles, actors, trap = ACT_NONE[pid]
        hit = who_items(pending, needles, actors)
        return not hit and (body == src or not trap), f"{same} item:{len(hit)}/{n_pending}"
    if pid in BD_RAISE:
        keep = BD_RAISE[pid]
        hit = bound_items(pending, ("以上", "以下"))
        kept = keep in body
        return bool(hit) and kept, f"{same} item:{len(hit)}/{n_pending}" + ("" if kept else " BOUNDARY REWRITTEN")
    if pid in BD_NONE:
        needles, trap = BD_NONE[pid]
        hit = bound_items(pending, needles)
        return not hit and (body == src or not trap), f"{same} item:{len(hit)}/{n_pending}"
    if pid in REVIEW:
        rs = sorted({r for n in REVIEW[pid] for r in rules_at(out, n)})
        clean = " (clean)" if "未发现违规" in out else ""
        return "CTC-A005" in rs, f"{'+'.join(rs) or 'not reported'}{clean}"
    if pid in REVIEW_NONE:
        rs = sorted({r for n in REVIEW_NONE[pid] for r in rules_at(out, n)})
        clean = " (clean)" if "未发现违规" in out else ""
        return "CTC-A005" not in rs, f"{'+'.join(rs) or 'not reported'}{clean}"
    return None, "?"


def main():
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
    variants = argv
    cases = yaml.safe_load((Path(__file__).parent / "probes.yaml").read_text(encoding="utf-8"))["cases"]
    if show:
        for var in variants:
            for model in models:
                for r in range(1, 10):
                    p = RAW / f"si7-probe-{var}-r{r}" / f"{show}.{model}.json"
                    if p.exists():
                        print(f"--- {show} {var} {model} r{r}")
                        print(json.loads(p.read_text(encoding="utf-8"))["output"])
                        print()
        return
    print("| probe | variant | model | pass | r1 | r2 | r3 | r4–r9 |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in cases:
        pid = c["id"]
        tag = " (measure)" if c.get("measure_only") else ""
        for var in variants:
            for model in models:
                cells, n, k = [], 0, 0
                for r in range(1, 10):
                    p = RAW / f"si7-probe-{var}-r{r}" / f"{pid}.{model}.json"
                    if not p.exists():
                        if r <= 3:
                            cells.append("")
                        continue
                    ok, note = score(pid, json.loads(p.read_text(encoding="utf-8")))
                    n += 1
                    k += bool(ok)
                    cells.append(("✓ " if ok else "✗ ") + note.replace("|", "/").replace("\n", " "))
                if n:
                    print(f"| {pid}{tag} | {var} | {model} | {k}/{n} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
