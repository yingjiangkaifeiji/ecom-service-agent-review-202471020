# 202471020 冉啟璇
"""课程内部雷同自检：报告段落 + 核心代码 token。

阈值：同题/非同题均以“最大段落覆盖 <40%、代码最大单文件覆盖 <40%”为核心。
本脚本只做课程内部辅助比对，不替代学校正式查重系统。
"""
from __future__ import annotations

import csv
import difflib
import json
import re
import subprocess
from pathlib import Path

BASE = Path("/home/user/Doubao/chats/38459114328029954")
PROJ = BASE / "202471020_冉啟璇_题目H"
OUT = PROJ / "06_过程" / "相似度自检"
OUT.mkdir(parents=True, exist_ok=True)

OUR_REPORT = PROJ / "04_报告" / "202471020-冉啟璇-题目H-分析报告.pdf"
OUR_SUMMARY = PROJ / "04_报告" / "202471020-冉啟璇-题目H-一页纸摘要.pdf"

TARGETS = [
    ("202471007 韩晓妍（同题 H）", BASE / "202471007_韩晓妍_题目H"),
    ("202471018 潘彦孜（同题 H）", BASE / "202471018_潘彦孜_题目H"),
    ("202471017 苗雨萌（题目 G）", BASE / "202471017_苗雨萌_题目G"),
    ("202471019 彭文茜（题目 G）", BASE / "202471019_彭文茜_题目G"),
    ("202471019 旧版模拟数据", BASE / "202471019_彭文茜_题目G_旧版模拟数据"),
    ("202471002 毕鑫宇（题目 G）", Path("/tmp/bixy/202471002_毕鑫宇_题目G")),
]


def pdf_text(path: Path) -> str:
    return subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)


def normalize(text: str) -> str:
    """保留中文、英文、数字，去空白与符号。"""
    return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]+", "", text)


def units(text: str, n: int = 8) -> set[str]:
    s = normalize(text)
    if len(s) < n:
        return {s} if s else set()
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def cover(a: set, b: set) -> float:
    return 100.0 * len(a & b) / len(a) if a else 0.0


def paragraphs(text: str, min_len: int = 40) -> list[str]:
    out = []
    for block in re.split(r"\n\s*\n", text):
        block = " ".join(block.split())
        if len(normalize(block)) >= min_len:
            out.append(block)
    return out


def longest_common_ratio(our_para: str, other: str) -> float:
    """最长公共连续片段 / 本段长度，用 difflib 找最长匹配块。"""
    a = normalize(our_para)
    b = normalize(other)
    if not a or not b:
        return 0.0
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    block = sm.find_longest_match(0, len(a), 0, len(b))
    return 100.0 * block.size / len(a)


def max_para(our_text: str, other_text: str) -> tuple[float, int, str]:
    best = (0.0, -1, "")
    others = paragraphs(other_text)
    # 把对方拼成段落集合；对每段找最长公共连续片段
    for i, p in enumerate(paragraphs(our_text)):
        for q in others:
            r = longest_common_ratio(p, q)
            if r > best[0]:
                best = (r, i, p[:70])
    return best


def code_files(base: Path) -> list[Path]:
    out = []
    for ext in ("*.py", "*.js", "*.mjs", "*.ts"):
        for p in base.rglob(ext):
            s = str(p)
            if any(x in s for x in ("/.git/", "__pycache__", "/node_modules/", "/.venv/")):
                continue
            out.append(p)
    return sorted(out)


def code_tokens(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    text = re.sub(r"//[^\n]*|#[^\n]*|/\*.*?\*/", "", text, flags=re.S)
    return re.findall(r"[A-Za-z_]\w+|\d+|[^\s]", text)


def grams(path: Path, n: int = 7) -> set[tuple]:
    t = code_tokens(path)
    return {tuple(t[i:i + n]) for i in range(len(t) - n + 1)}


def max_code(our_files: list[Path], other_files: list[Path]) -> tuple[float, str, str]:
    best = (0.0, "", "")
    for a in our_files:
        A = grams(a)
        if not A:
            continue
        for b in other_files:
            B = grams(b)
            if not B:
                continue
            r = cover(A, B)
            if r > best[0]:
                best = (r, str(a.relative_to(PROJ)), str(b.relative_to(b.parents[1])))
    return best


def choose_report(base: Path) -> Path | None:
    cands = sorted((base / "04_报告").glob("*.pdf"))
    for p in cands:
        if "摘要" in p.name:
            continue
        if "报告" in p.name or "实训" in p.name:
            return p
    return cands[0] if cands else None


def main():
    our_report = pdf_text(OUR_REPORT)
    our_summary = pdf_text(OUR_SUMMARY)
    our_code = code_files(PROJ)
    rows = []
    detail = {}

    for name, base in TARGETS:
        target = choose_report(base)
        if not target:
            rows.append([name, "未找到", "", "", "", "", "缺文件"])
            continue
        other = pdf_text(target)
        overall = cover(units(our_report), units(other))
        mp, idx, excerpt = max_para(our_report, other)
        cp, cf, of = max_code(our_code, code_files(base))
        status = "通过" if max(mp, cp) < 40 else "需修改"
        rows.append([name, target.name, f"{overall:.2f}", f"{mp:.2f}", f"{cp:.2f}", status])
        detail[name] = {
            "report": target.name,
            "report_overall_8gram": round(overall, 2),
            "max_para": round(mp, 2),
            "max_para_index": idx,
            "max_para_excerpt": excerpt,
            "code_max": round(cp, 2),
            "code_our_file": cf,
            "code_other_file": of,
        }

    # 摘要只做辅助
    summary_pairs = []
    for name, base in TARGETS:
        p = next(iter(sorted((base / "04_报告").glob("*摘要*.pdf"))), None)
        if p:
            summary_pairs.append([name, f"{cover(units(our_summary), units(pdf_text(p))):.2f}"])

    with (OUT / "相似度自检.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["对比对象", "报告文件", "报告总体8-gram覆盖%", "最大段落覆盖%", "代码最大单文件覆盖%", "判定"])
        w.writerows(rows)

    (OUT / "相似度自检.json").write_text(json.dumps({
        "method": "报告：8-gram 总体覆盖 + difflib 最长公共连续片段/段；代码：去注释后 token 7-gram 单文件覆盖；阈值 40%",
        "targets": detail,
        "summary_overall": summary_pairs,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# 202471020 冉啟璇 题目 H 内部雷同自检",
        "",
        "## 方法",
        "",
        "- 报告：PDF 提取正文，保留中文/英文/数字，去空白与符号；计算 8-gram 总体覆盖，并用 `difflib` 找每段最长公共连续片段，除以本段长度，得到最大段落覆盖。",
        "- 代码：去掉注释后按 token 7-gram 计算，逐文件取最大覆盖；不只看变量名，而看连续 7 个 token 的结构。",
        "- 阈值：同题与跨题均以 **最大段落覆盖 <40%、代码最大单文件覆盖 <40%** 为核心判定；总体覆盖率只作辅助。",
        "",
        "## 结果",
        "",
        "| 对比对象 | 报告文件 | 报告总体 8-gram | 最大段落 | 代码最大单文件 | 判定 |",
        "|---|---|---:|---:|---:|---|",
    ]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    lines += [
        "",
        "## 说明",
        "",
        "- 同题 H 共用同一份官方数据，业务术语、数字与表格标题天然重合；判定看“整段连续复制”，不是看单个术语。",
        "- 本报告与 202471018 的封面版式均来自学院模板，版式相似不构成正文雷同；正文论证顺序、图表、表格与代码均按本项目数据重写。",
        "- 未使用任何公开 notebook；代码从原始 CSV 重新实现，未复用旧项目中间结果。",
        "- 本自检为课程内部辅助，不替代学校正式查重系统。",
    ]
    (OUT / "相似度自检报告.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print("saved", OUT)


if __name__ == "__main__":
    main()
