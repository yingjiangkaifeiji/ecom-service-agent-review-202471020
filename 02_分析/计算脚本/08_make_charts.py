# 202471020 冉啟璇
"""生成报告用图 1—5；图 6 为客服助手真实截图。"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
OUT = ROOT / "04_报告" / "图表"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "AR PL UKai CN"]
plt.rcParams["axes.unicode_minus"] = False
INK = "#1d2b26"
MUTED = "#6b7c74"
GREEN = "#2d6f5d"
GREEN2 = "#6aa88e"
SAND = "#d7a35a"
RED = "#a64b45"
GRID = "#e4ebe6"


def save(fig, name):
    fig.savefig(OUT / name, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def flow():
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.2); ax.axis("off")
    steps = [
        ("01", "盘点", "原始表只读\n去重 / 空文本\n反讽 / 刷单"),
        ("02", "定版", "v1 / v2 / v2.1\n按发生日期\n裁定"),
        ("03", "归因", "30 条人工基准\n六类规则\n逐条对账"),
        ("04", "评测", "28 题设计集\n10 题压力集\n8 题盲测"),
        ("05", "交付", "报告、助手、过程卡\n全部可回表"),
    ]
    for i, (num, title, sub) in enumerate(steps):
        x = 0.35 + i * 2.32
        box = FancyBboxPatch((x, 1.25), 1.95, 2.35, boxstyle="round,pad=0.08,rounding_size=0.12",
                             linewidth=1.2, edgecolor="#cadbd2", facecolor="#f7faf8")
        ax.add_patch(box)
        ax.text(x + 0.16, 3.18, num, fontsize=12, color=GREEN2, fontweight="bold")
        ax.text(x + 0.16, 2.78, title, fontsize=18, color=INK, fontweight="bold")
        ax.text(x + 0.16, 2.40, sub, fontsize=8.6, color=MUTED, va="top", linespacing=1.55, wrap=True)
        if i < 4:
            ax.annotate("", xy=(x + 2.18, 2.42), xytext=(x + 1.98, 2.42),
                        arrowprops=dict(arrowstyle="-|>", color=GREEN2, lw=1.3))
    ax.text(0.35, 0.55, "一条主线：先把口径说清楚，再让助手回答；所有结论能回到原始行。",
            fontsize=11, color=GREEN, fontweight="bold")
    save(fig, "图1_分析路线.png")


def attribution():
    df = pd.read_csv(MID / "归因对比.csv", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(10, 6.2))
    y = range(len(df))
    ax.barh([i + 0.18 for i in y], df["主表占比%"], height=0.32, color=GREEN, label="主表 2025-06—2026-11")
    ax.barh([i - 0.18 for i in y], df["12月占比%"], height=0.32, color=SAND, label="12 月增量")
    for i, (a, b) in enumerate(zip(df["主表占比%"], df["12月占比%"])):
        ax.text(a + 0.6, i + 0.18, f"{a:.1f}%", va="center", fontsize=9, color=GREEN)
        ax.text(b + 0.6, i - 0.18, f"{b:.1f}%", va="center", fontsize=9, color="#9b6a25")
    ax.set_yticks(list(y)); ax.set_yticklabels(df["归因"], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("占差评比例（%）", fontsize=10)
    ax.set_xlim(0, 42)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    ax.set_title("差评归因：服务与履约是主表主矛盾，12 月质量类抬头", fontsize=14, loc="left", color=INK, pad=12)
    save(fig, "图2_归因对比.png")


def sla():
    df = pd.read_csv(MID / "SLA分类型.csv", encoding="utf-8-sig").sort_values("首响超时率%")
    fig, ax = plt.subplots(figsize=(10, 6.2))
    y = range(len(df))
    for i, (_, row) in enumerate(df.iterrows()):
        a, b = row["首响超时率%"], row["解决超时率%"]
        ax.plot([a, b], [i, i], color="#c9d8d0", lw=2.2, zorder=1)
        ax.scatter(a, i, s=80, color=GREEN2, zorder=3, label="首响超时" if i == 0 else None)
        ax.scatter(b, i, s=80, color=RED, zorder=3, label="解决超时" if i == 0 else None)
        ax.text(a - 2.4, i, f"{a:.0f}%", ha="right", va="center", fontsize=8.5, color=GREEN)
        ax.text(b + 2.2, i, f"{b:.0f}%", ha="left", va="center", fontsize=8.5, color=RED)
    ax.set_yticks(list(y)); ax.set_yticklabels(df["issue_type"], fontsize=11)
    ax.set_xlim(0, 110); ax.set_xlabel("超时率（%）", fontsize=10)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    ax.set_title("同一张工单表，两套 SLA 口径相差近 58 个百分点", fontsize=14, loc="left", color=INK, pad=12)
    save(fig, "图3_SLA双口径.png")


def timeline():
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.0); ax.axis("off")
    # 时间轴
    ax.plot([0.6, 11.4], [1.95, 1.95], color="#c7d7cf", lw=4, solid_capstyle="round", zorder=1)
    spans = [
        (0.7, 4.4, "v1", "2025-06-01—2026-03-31", "7 天退货 / 15 天换货\n首响 12h / 物流 72h 赔 5%", "#8ba99b"),
        (4.5, 8.1, "v2", "2026-04-01—2026-11-30", "15 天退货 / 30 天换货\n首响 4h / 物流 48h 赔 8%", GREEN),
        (8.2, 11.3, "v2.1", "2026-12-01 起", "金卡运费单笔≤20 元\n其余同 v2", SAND),
    ]
    for x0, x1, name, dates, desc, color in spans:
        ax.add_patch(FancyBboxPatch((x0, 2.2), x1 - x0, 1.85, boxstyle="round,pad=0.04,rounding_size=0.08",
                                    facecolor=color, edgecolor="none", alpha=0.93))
        ax.text(x0 + 0.12, 3.62, name, color="white", fontsize=16, fontweight="bold")
        ax.text(x0 + 0.12, 3.18, dates, color="white", fontsize=9)
        ax.text(x0 + 0.12, 2.78, desc, color="white", fontsize=8.2, va="top", linespacing=1.55)
        ax.plot([x0, x0], [1.82, 2.2], color=color, lw=1.2)
        ax.scatter([x0], [1.82], color=color, s=28, zorder=3)
    ax.text(0.6, 1.15, "定版规则：先看工单/评价发生日期，再看条款；12 月不能沿用 v2 的“金卡全免”。",
            fontsize=10.5, color=GREEN, fontweight="bold")
    ax.text(0.6, 0.55, "v1/v2 已历史；v2.1 现行。历史回答必须带生效区间，不能冒充现行。",
            fontsize=9.5, color=MUTED)
    save(fig, "图4_政策版本时间轴.png")


def evaluation():
    data = pd.read_json(MID / "eval_summary.json", typ="series")
    labels = ["设计集\n28 题", "压力集首跑\n10 题", "压力集修正\n10 题", "盲测\n8 题"]
    rates = [data["design"]["rate"], data["stress_first"]["rate"], data["stress_final"]["rate"], data["blind"]["rate"]]
    colors = [GREEN, SAND, GREEN2, GREEN]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    bars = ax.bar(labels, rates, color=colors, width=0.52)
    for b, r in zip(bars, rates):
        ax.text(b.get_x() + b.get_width() / 2, r + 2, f"{r:.0f}%", ha="center", va="bottom", fontsize=12, fontweight="bold", color=INK)
    ax.set_ylim(0, 112); ax.set_ylabel("通过率（%）", fontsize=10)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.set_title("评测不粉饰：首跑 60%，补口语同义词后 100%\n设计集与知识库同源，100% 是上限值；盲测只跑最终版。",
                 fontsize=12, loc="left", color=INK, pad=12)
    save(fig, "图5_评测通过率.png")


if __name__ == "__main__":
    flow(); attribution(); sla(); timeline(); evaluation()
    print("charts saved", sorted(p.name for p in OUT.glob("图*.png")))
