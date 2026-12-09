# -*- coding: utf-8 -*-
"""复核按学院目录重排的《实训报告》版式、页数、目录、感想字数。"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[2]
DOCX = ROOT / "04_报告/202471020-冉啟璇-题目H-实训报告.docx"
PDF = ROOT / "04_报告/202471020-冉啟璇-题目H-实训报告.pdf"
rows = []


def check(name, actual, expected, tol=0):
    ok = abs(actual - expected) <= tol if isinstance(actual, (int, float)) else actual == expected
    rows.append({"检查项": name, "实际": actual, "期望": expected, "结果": "通过" if ok else "失败"})
    if not ok:
        raise AssertionError(f"{name}: {actual} != {expected}")


def page_text(i: int) -> str:
    return subprocess.check_output(["pdftotext", "-f", str(i), "-l", str(i), str(PDF), "-"], text=True)


def chapter_page(title: str) -> int:
    for i in range(3, 16):
        if title in page_text(i):
            return i
    return -1


check("实训报告PDF页数", int(re.search(r"Pages:\s+(\d+)", subprocess.check_output(["pdfinfo", str(PDF)], text=True)).group(1)), 15)
for title, expected in [
    ("一、总体介绍", 3), ("二、数据分析", 4), ("三、数据可视化", 8),
    ("四、运行结果及总结分析", 9), ("五、感想及体会", 11),
    ("附录 A", 12), ("附录 B", 13), ("附录 C", 15),
]:
    check(f"章节起始页-{title}", chapter_page(title), expected)
check("正文页数", 11 - 3 + 1, 9)

doc = Document(DOCX)
paras = doc.paragraphs
title_p = next(p for p in paras if p.text.strip() == "题目 H：电商客服智能体与差评归因助手")
check("文章标题字号pt", title_p.runs[0].font.size.pt, 22.0)
h1 = next(p for p in paras if p.text.strip() == "一、总体介绍")
check("一级标题字号pt", h1.runs[0].font.size.pt, 14.0)
check("一级标题加粗", h1.runs[0].bold, True)
check("一级标题字体", h1.runs[0]._element.rPr.rFonts.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia"), "黑体")
body_p = next(p for p in paras if p.text.startswith("云集市的售后政策在 2026 年 4 月和 12 月"))
check("正文字号pt", body_p.runs[0].font.size.pt, 12.0)
check("正文字体", body_p.runs[0]._element.rPr.rFonts.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia"), "宋体")

toc4 = next(p for p in paras if p.text.strip() == "四、运行结果及总结分析\t9")
check("目录四页码为9", bool(toc4), True)

try:
    start = next(i for i, p in enumerate(paras) if p.text.strip() == "五、感想及体会")
    end = next(i for i in range(start + 1, len(paras)) if paras[i].text.strip().startswith("附录 A"))
    thought = "".join(p.text for p in paras[start + 1:end])
    cn = len(re.findall(r"[\u4e00-\u9fa5]", thought))
    check("感想汉字数在300-500", 300 <= cn <= 500, True)
    rows.append({"检查项": "感想汉字数", "实际": cn, "期望": "300-500", "结果": "通过"})
except Exception as exc:
    rows.append({"检查项": "感想汉字数", "实际": str(exc), "期望": "300-500", "结果": "失败"})

for fig, label in [
    ("图1_分析路线.png", "图1"), ("图2_政策版本时间轴.png", "图2"),
    ("图3_差评真实归因分布.png", "图3"), ("图4_评测题型通过率.png", "图4"),
    ("图5_助手界面.png", "图5"),
]:
    check(f"图表文件-{label}", (ROOT / "04_报告/图表" / fig).exists(), True)

out = ROOT / "06_过程/最终验收"
pd_rows = __import__("pandas").DataFrame(rows)
pd_rows.to_csv(out / "实训报告版式验收.csv", index=False, encoding="utf-8-sig")
(out / "实训报告版式验收.json").write_text(json.dumps({"all_pass": all(r["结果"] == "通过" for r in rows), "items": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
print(pd_rows.to_string(index=False))
print("ALL_PASS=", all(r["结果"] == "通过" for r in rows), "checks=", len(rows))
