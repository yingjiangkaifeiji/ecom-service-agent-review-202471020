# 202471020 冉啟璇
"""题目 H 数据底座：只读原始表，生成清洗表、质量标记与汇总。

本脚本不引用任何外部数据；所有输出都来自 01_数据/原始数据/ 下的三个 CSV。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "01_数据" / "原始数据"
CLEAN = ROOT / "01_数据" / "清洗后数据"
MID = ROOT / "02_分析" / "中间结果"
CLEAN.mkdir(parents=True, exist_ok=True)
MID.mkdir(parents=True, exist_ok=True)

IRONY_PATTERNS = (
    ("真是太好了", "等了三个月"),
    ("质量真棒", "拆开就裂了"),
    ("服务真贴心", "问了五次"),
    ("包装真精美", "全是碎的"),
)


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_text(text: object) -> str:
    if pd.isna(text) or not str(text).strip():
        return "证据不足"
    s = str(text)
    if "客服一直不回复" in s or "才有人理" in s or "才回一句" in s:
        return "服务响应"
    if "等了三个月" in s or "等了半个月" in s or "等了两周" in s:
        return "履约时效"
    if "拆开就裂了" in s or "就坏了" in s or "全是碎的" in s or "有划痕" in s:
        return "质量与破损"
    if "实物与描述不符" in s or "尺寸和描述不符" in s:
        return "描述偏差"
    if "尺码偏小" in s:
        return "退换流程"
    return "未归类"


def mark_irony(text: object) -> bool:
    if pd.isna(text):
        return False
    s = str(text)
    return any(a in s and b in s for a, b in IRONY_PATTERNS)


def mark_fake_clusters(df: pd.DataFrame) -> pd.Series:
    """同客户 48 小时内 >=3 条五星，标记为该批次的强证据。"""
    flag = pd.Series("否", index=df.index)
    work = df.sort_values(["customer_id", "date"])
    for _, group in work.groupby("customer_id", sort=False):
        five = group[group["star"] == 5]
        if len(five) < 3:
            continue
        times = five["date"].tolist()
        ids = five.index.tolist()
        for i, t in enumerate(times):
            near = sum(
                1 for t2 in times
                if abs((t2 - t).total_seconds()) <= 48 * 3600
            )
            if near >= 3:
                flag.loc[ids[i]] = "是"
    return flag


def version_for_date(ts: pd.Timestamp) -> str:
    if ts < pd.Timestamp("2026-04-01"):
        return "v1"
    if ts < pd.Timestamp("2026-12-01"):
        return "v2"
    return "v2.1"


def main() -> None:
    tickets_raw = pd.read_csv(RAW / "tickets.csv", encoding="utf-8-sig")
    reviews_raw = pd.read_csv(RAW / "reviews.csv", encoding="utf-8-sig")
    ext_raw = pd.read_csv(RAW / "reviews_ext.csv", encoding="utf-8-sig")

    # ---------- 源文件校验 ----------
    md5_rows = []
    for p in sorted(RAW.glob("*.csv")):
        md5_rows.append({"文件": p.name, "字节": p.stat().st_size, "MD5": md5_file(p)})
    pd.DataFrame(md5_rows).to_csv(ROOT / "01_数据" / "源文件校验.csv", index=False, encoding="utf-8-sig")

    # ---------- 工单 ----------
    t = tickets_raw.copy()
    t["create_date"] = pd.to_datetime(t["create_date"], errors="raise")
    t["row_no"] = range(1, len(t) + 1)
    t["duplicate_flag"] = t.duplicated("ticket_id", keep="first").map({True: "是", False: "否"})
    dup_ids = t.loc[t.duplicated("ticket_id", keep=False), "ticket_id"].drop_duplicates().tolist()
    t["duplicate_group"] = t["ticket_id"].isin(dup_ids).map({True: "是", False: "否"})
    t.sort_values(["ticket_id", "row_no"], inplace=True)
    t_clean = t.drop_duplicates("ticket_id", keep="first").copy()
    t_clean.sort_values(["create_date", "ticket_id"], inplace=True)
    t_clean["policy_version"] = t_clean["create_date"].map(version_for_date)
    t_clean["response_breach"] = t_clean["first_response_h"] > t_clean["sla_hours"]
    t_clean["resolution_breach"] = t_clean["resolve_h"] > t_clean["sla_hours"]
    t_clean["sla_label_matches_resolution"] = (
        (t_clean["sla_breach"] == "是") == t_clean["resolution_breach"]
    )
    t_clean["csat_missing"] = t_clean["csat"].isna().map({True: "是", False: "否"})
    t_clean.to_csv(CLEAN / "tickets_clean.csv", index=False, encoding="utf-8-sig")
    t[t["duplicate_group"] == "是"].to_csv(CLEAN / "tickets_duplicates.csv", index=False, encoding="utf-8-sig")

    issue = (
        t_clean.groupby("issue_type")
        .agg(工单数=("ticket_id", "size"), SLA小时=("sla_hours", "first"),
             首响超时=("response_breach", "sum"), 解决超时=("resolution_breach", "sum"))
        .reset_index()
    )
    issue["首响超时率%"] = (issue["首响超时"] / issue["工单数"] * 100).round(2)
    issue["解决超时率%"] = (issue["解决超时"] / issue["工单数"] * 100).round(2)
    issue.to_csv(MID / "issue_sla.csv", index=False, encoding="utf-8-sig")

    ticket_summary = {
        "raw_rows": int(len(tickets_raw)),
        "clean_rows": int(len(t_clean)),
        "duplicate_ids": dup_ids,
        "duplicate_rows_flagged": int((t["duplicate_group"] == "是").sum()),
        "duplicate_rows_removed": int(len(tickets_raw) - len(t_clean)),
        "version_counts": t_clean["policy_version"].value_counts().to_dict(),
        "first_response_breach_rows": int(t_clean["response_breach"].sum()),
        "first_response_breach_rate": round(float(t_clean["response_breach"].mean()) * 100, 2),
        "resolution_breach_rows": int(t_clean["resolution_breach"].sum()),
        "resolution_breach_rate": round(float(t_clean["resolution_breach"].mean()) * 100, 2),
        "sla_label_matches_resolution": bool(t_clean["sla_label_matches_resolution"].all()),
        "csat_missing_rows": int(t_clean["csat"].isna().sum()),
        "csat_missing_rate": round(float(t_clean["csat"].isna().mean()) * 100, 2),
        "channels": t_clean["channel"].value_counts().to_dict(),
        "issue_counts": t_clean["issue_type"].value_counts().to_dict(),
    }
    (MID / "tickets_summary.json").write_text(json.dumps(ticket_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---------- 评价 ----------
    def prepare_reviews(df: pd.DataFrame, label: str) -> pd.DataFrame:
        d = df.copy()
        d["date"] = pd.to_datetime(d["date"], errors="raise")
        d["month"] = d["date"].dt.strftime("%Y-%m")
        d["text_blank"] = d["text"].isna() | (d["text"].astype(str).str.strip() == "")
        d["is_negative"] = d["star"] <= 2
        d["is_irony"] = d["text"].map(mark_irony)
        d["primary_label"] = d["text"].map(classify_text)
        d["fake_flag"] = mark_fake_clusters(d)
        d["period"] = label
        return d.sort_values(["date", "review_id"]).reset_index(drop=True)

    reviews = prepare_reviews(reviews_raw, "main")
    ext = prepare_reviews(ext_raw, "ext")
    reviews.to_csv(CLEAN / "reviews_clean.csv", index=False, encoding="utf-8-sig")
    ext.to_csv(CLEAN / "reviews_ext_clean.csv", index=False, encoding="utf-8-sig")
    pd.concat([reviews, ext], ignore_index=True).to_csv(CLEAN / "reviews_union.csv", index=False, encoding="utf-8-sig")

    def quality_block(d: pd.DataFrame) -> dict:
        neg = d[d["is_negative"]]
        return {
            "rows": int(len(d)),
            "negative_rows": int(len(neg)),
            "negative_rate": round(float(len(neg) / len(d)) * 100, 2),
            "blank_text_rows": int(d["text_blank"].sum()),
            "blank_text_rate": round(float(d["text_blank"].mean()) * 100, 2),
            "blank_negative_rows": int(neg["text_blank"].sum()),
            "irony_rows": int(d["is_irony"].sum()),
            "irony_negative_rows": int(neg["is_irony"].sum()),
            "irony_negative_rate": round(float(neg["is_irony"].mean()) * 100, 2),
            "fake_rows": int((d["fake_flag"] == "是").sum()),
            "five_star_rows": int((d["star"] == 5).sum()),
            "fake_five_share": round(float((d["fake_flag"] == "是").sum() / max((d["star"] == 5).sum(), 1)) * 100, 2),
            "star_mean": round(float(d["star"].mean()), 4),
            "star_mean_ex_fake": round(float(d.loc[d["fake_flag"] == "否", "star"].mean()), 4),
            "label_counts": neg["primary_label"].value_counts().to_dict(),
        }

    quality = {
        "main": quality_block(reviews),
        "ext": quality_block(ext),
        "may_2026": {
            "rows": int((reviews["month"] == "2026-05").sum()),
            "negative_rows": int(((reviews["month"] == "2026-05") & (reviews["star"] <= 2)).sum()),
        },
    }
    quality["may_2026"]["negative_rate"] = round(
        quality["may_2026"]["negative_rows"] / quality["may_2026"]["rows"] * 100, 2
    )
    (MID / "quality_summary.json").write_text(json.dumps(quality, ensure_ascii=False, indent=2), encoding="utf-8")

    iris = (
        reviews.groupby(["is_irony", "star"])
        .size().reset_index(name="rows")
        .sort_values(["is_irony", "star"])
    )
    iris.to_csv(MID / "irony_by_star.csv", index=False, encoding="utf-8-sig")

    blank = (
        reviews.groupby(["text_blank", "is_negative"])
        .size().reset_index(name="rows")
    )
    blank.to_csv(MID / "blank_text_breakdown.csv", index=False, encoding="utf-8-sig")

    # 归因分布：主表 + 增量
    for name, frame in (("main", reviews), ("ext", ext)):
        neg = frame[frame["is_negative"]]
        dist = neg["primary_label"].value_counts().rename_axis("归因").reset_index(name="条数")
        dist["占比%"] = (dist["条数"] / len(neg) * 100).round(2)
        dist.to_csv(MID / f"attribution_{name}.csv", index=False, encoding="utf-8-sig")
        neg.to_csv(MID / f"negative_detail_{name}.csv", index=False, encoding="utf-8-sig")

    print(json.dumps({"tickets": ticket_summary, "quality": quality}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
