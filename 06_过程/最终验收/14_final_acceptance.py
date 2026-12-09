# -*- coding: utf-8 -*-
"""最终验收：把报告核心数字重新从清洗数据与中间结果算一遍并断言。"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
rows = []


def check(name, actual, expected, tol=0):
    ok = abs(actual - expected) <= tol if isinstance(actual, (int, float)) else actual == expected
    rows.append({"检查项": name, "实际": actual, "期望": expected, "结果": "通过" if ok else "失败"})
    if not ok:
        raise AssertionError(f"{name}: actual={actual}, expected={expected}")


tickets = pd.read_csv(ROOT / "01_数据/清洗后数据/tickets_clean.csv", encoding="utf-8-sig")
reviews = pd.read_csv(ROOT / "01_数据/清洗后数据/reviews_clean.csv", encoding="utf-8-sig")
ext = pd.read_csv(ROOT / "01_数据/清洗后数据/reviews_ext_clean.csv", encoding="utf-8-sig")

check("清洗后工单行数", len(tickets), 2731)
check("主表评价条数", len(reviews), 3590)
check("主表差评条数", int(reviews["is_negative"].sum()), 1466)
check("主表差评率%", round(reviews["is_negative"].mean() * 100, 2), 40.84, 0.01)
check("空文本条数", int(reviews["text_blank"].sum()), 287)
check("空文本中差评", int((reviews["text_blank"] & reviews["is_negative"]).sum()), 118)
check("反讽条数", int(reviews["is_irony"].sum()), 624)
check("反讽中1-2星", int((reviews["is_irony"] & reviews["star"].le(2)).sum()), 505)
fake = int(reviews["fake_flag"].eq("是").sum())
check("刷单强证据", fake, 8)
check("刷单占五星%", round(fake / int(reviews["star"].eq(5).sum()) * 100, 2), 0.75, 0.01)
check("星级均值", round(reviews["star"].mean(), 4), 3.0786, 0.0001)
check("剔除强证据均值", round(reviews.loc[reviews["fake_flag"].ne("是"), "star"].mean(), 4), 3.0743, 0.0001)

check("12月增量条数", len(ext), 500)
check("12月差评", int(ext["is_negative"].sum()), 175)
check("12月差评率%", round(ext["is_negative"].mean() * 100, 2), 35.00, 0.01)
check("12月空文本", int(ext["text_blank"].sum()), 26)
check("12月反讽", int(ext["is_irony"].sum()), 40)

lab = pd.read_csv(ROOT / "02_分析/人工标注/差评人工标注_30条.csv", encoding="utf-8-sig")
check("人工基准条数", len(lab), 30)
dist = lab["primary_label"].value_counts().to_dict()
for k, v in {"履约时效": 9, "描述偏差": 6, "证据不足": 5, "服务响应": 4, "质量与破损": 4, "退换流程": 2}.items():
    check(f"人工分布-{k}", int(dist.get(k, 0)), v)
check("人工与助手一致", int(lab["match"].eq("一致").sum()), 28)
check("一致率%", round(lab["match"].eq("一致").mean() * 100, 2), 93.33, 0.01)

kb = json.loads((ROOT / "02_分析/中间结果/kb_summary.json").read_text())
check("知识库条数", kb["entries"], 32)
check("v1条数", kb["by_version"]["v1"], 7)
check("v2条数", kb["by_version"]["v2"], 9)
check("v2.1条数", kb["by_version"]["v2.1"], 10)
check("FAQ条数", kb["by_version"]["FAQ"], 6)
check("政策差异", kb["diff_count"], 9)
check("版本卡", kb["cards"], 4)

ev = json.loads((ROOT / "02_分析/中间结果/eval_summary.json").read_text())
check("设计集通过", ev["design"]["pass"], 28)
check("设计集总数", ev["design"]["total"], 28)
check("压力集首跑", ev["stress_first"]["pass"], 6)
check("压力集终跑", ev["stress_final"]["pass"], 10)
check("盲测", ev["blind"]["pass"], 8)

# PDF 页数
for rel, pages in [
    ("04_报告/202471020-冉啟璇-题目H-分析报告.pdf", 16),
    ("04_报告/202471020-冉啟璇-题目H-一页纸摘要.pdf", 1),
    ("05_演示/202471020-冉啟璇-题目H-演讲稿.pdf", 2),
]:
    out = subprocess.check_output(["pdfinfo", str(ROOT / rel)], text=True)
    n = int(next(x.split(":")[1] for x in out.splitlines() if x.startswith("Pages:")))
    check(f"PDF页数-{Path(rel).name}", n, pages)

# 视频（提交包可能不含视频，此时按“未随包提交”记录）
video = ROOT / "05_演示/202471020-冉啟璇-题目H-演示视频.mp4"
if video.exists():
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(video)
    ], text=True)
    check("视频秒数", round(float(out.strip()), 3), 217.864, 0.01)
else:
    check("演示视频", "未随包提交", "未随包提交")

# 单文件助手可独立打开
html = (ROOT / "03_应用/客服助手.html").read_text(encoding="utf-8")
check("助手HTML含知识库", "__KB__" in html or "const KB" in html, True)
check("助手HTML含拒答", "拒答" in html, True)
check("助手HTML无外链脚本", "<script src=\"http" not in html, True)

out_dir = ROOT / "06_过程/最终验收"
df = pd.DataFrame(rows)
df.to_csv(out_dir / "最终验收结果.csv", index=False, encoding="utf-8-sig")
(out_dir / "最终验收结果.json").write_text(
    json.dumps({"all_pass": bool((df["结果"] == "通过").all()), "items": rows}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(df.to_string(index=False))
print(f"\nALL_PASS={bool((df['结果'] == '通过').all())}  checks={len(df)}")
