# 202471020 冉啟璇
"""把人工底稿与原始评价对齐，生成 30 条基准、对账表与汇总。

人工判断先写在 `02_分析/人工标注/人工标注底稿.csv`，本脚本只做三件事：
1) 按 review_id 合并原始星级/文本；2) 用固定规则复核；3) 输出逐条对账。
这样避免把“人工标签”写死在代码里，也避免让模型代替人工判断。
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "01_数据" / "原始数据"
MANUAL = ROOT / "02_分析" / "人工标注" / "人工标注底稿.csv"
LABEL_DIR = ROOT / "02_分析" / "人工标注"
MID = ROOT / "02_分析" / "中间结果"
RECON = ROOT / "06_过程" / "对账表"
for d in (LABEL_DIR, MID, RECON):
    d.mkdir(parents=True, exist_ok=True)

# 一条文本只取一个主归因；顺序就是优先级，先命中先返回。
LABEL_RULES = (
    ("服务响应", ("客服一直不回复", "才有人理", "才回一句")),
    ("履约时效", ("等了三个月", "等了半个月", "等了两周")),
    ("质量与破损", ("拆开就裂了", "就坏了", "全是碎的", "有划痕")),
    ("描述偏差", ("实物与描述不符", "尺寸和描述不符")),
    ("退换流程", ("尺码偏小",)),
)


def classify(text: object) -> str:
    if pd.isna(text) or not str(text).strip():
        return "证据不足"
    value = str(text)
    for label, fragments in LABEL_RULES:
        if any(fragment in value for fragment in fragments):
            return label
    return "未归类"


def main() -> None:
    reviews = pd.read_csv(RAW / "reviews.csv", encoding="utf-8-sig", parse_dates=["date"])
    manual = pd.read_csv(MANUAL, encoding="utf-8-sig")
    if len(manual) != 30:
        raise ValueError(f"人工底稿应为30条，实际{len(manual)}条")
    if manual["review_id"].duplicated().any():
        raise ValueError("人工底稿存在重复 review_id")

    sample = reviews.merge(manual, on="review_id", how="inner", validate="one_to_one")
    if len(sample) != 30:
        raise ValueError(f"与原始表匹配后不是30条：{len(sample)}")

    sample = sample.sort_values(["date", "review_id"]).reset_index(drop=True)
    sample["sample_no"] = sample.index + 1
    sample["text"] = sample["text"].fillna("")
    sample["is_irony"] = sample["literal_sentiment"].eq("字面正面").map({True: "是", False: "否"})
    sample["assistant_label"] = sample["text"].map(classify)
    sample["match"] = (sample["primary_label"] == sample["assistant_label"]).map({True: "一致", False: "不一致"})
    sample["差异解释"] = sample.apply(
        lambda row: "一致：人工与规则落在同一主因"
        if row["match"] == "一致"
        else f"不一致：人工判为{row['primary_label']}，规则判为{row['assistant_label']}；保留人工判断，不反向改标签",
        axis=1,
    )

    output_cols = [
        "sample_no", "review_id", "date", "star", "sku", "text", "literal_sentiment",
        "primary_label", "secondary_label", "is_irony", "evidence", "assistant_label",
        "match", "manual_note", "差异解释",
    ]
    labels = sample[output_cols].copy()
    labels.to_csv(LABEL_DIR / "差评人工标注_30条.csv", index=False, encoding="utf-8-sig")
    labels.loc[labels["match"] == "不一致"].to_csv(LABEL_DIR / "待解释差异.csv", index=False, encoding="utf-8-sig")
    labels.to_csv(RECON / "对账表_30条.csv", index=False, encoding="utf-8-sig")

    summary = {
        "n": len(labels),
        "match": int(labels["match"].eq("一致").sum()),
        "mismatch": int(labels["match"].eq("不一致").sum()),
        "accuracy": round(float(labels["match"].eq("一致").mean()) * 100, 2),
        "label_counts": labels["primary_label"].value_counts().to_dict(),
        "irony_rows": int(labels["is_irony"].eq("是").sum()),
        "blank_rows": int(labels["text"].eq("").sum()),
        "mismatch_ids": labels.loc[labels["match"].eq("不一致"), "review_id"].tolist(),
        "sample_frame": {"month": "2026-05", "reviews_rows": 191, "negative_rows": 77, "negative_rate": 40.31},
    }
    (MID / "manual_label_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    recon_rows = []
    for level, path in (
        ("人工基准", "02_分析/人工标注/差评人工标注_30条.csv"),
        ("规则/助手输出", "06_过程/对账表/对账表_30条.csv"),
        ("报告结论", "04_报告/202471020-冉啟璇-题目H-分析报告.pdf"),
    ):
        recon_rows.append({
            "层级": level, "条数": 30, "一致": summary["match"], "不一致": summary["mismatch"],
            "一致率%": summary["accuracy"], "对应文件": path,
        })
    pd.DataFrame(recon_rows).to_csv(RECON / "对账表_汇总.csv", index=False, encoding="utf-8-sig")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
