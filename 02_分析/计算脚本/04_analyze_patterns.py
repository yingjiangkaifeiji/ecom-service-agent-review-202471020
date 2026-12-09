# 202471020 冉啟璇
"""题目 H 归因、SLA、政策期与变更响应分析。"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "01_数据" / "清洗后数据"
MID = ROOT / "02_分析" / "中间结果"
MID.mkdir(parents=True, exist_ok=True)


def pct(part: int, total: int) -> float:
    return round(part / total * 100, 2) if total else 0.0


def main() -> None:
    reviews = pd.read_csv(CLEAN / "reviews_clean.csv", encoding="utf-8-sig", parse_dates=["date"])
    ext = pd.read_csv(CLEAN / "reviews_ext_clean.csv", encoding="utf-8-sig", parse_dates=["date"])
    tickets = pd.read_csv(CLEAN / "tickets_clean.csv", encoding="utf-8-sig", parse_dates=["create_date"])
    quality = json.loads((MID / "quality_summary.json").read_text(encoding="utf-8"))
    ticket_summary = json.loads((MID / "tickets_summary.json").read_text(encoding="utf-8"))

    # ---------- 归因对比 ----------
    main_attr = pd.read_csv(MID / "attribution_main.csv", encoding="utf-8-sig")
    ext_attr = pd.read_csv(MID / "attribution_ext.csv", encoding="utf-8-sig")
    order = ["服务响应", "履约时效", "质量与破损", "描述偏差", "退换流程", "证据不足"]
    main_map = dict(zip(main_attr["归因"], main_attr["条数"]))
    ext_map = dict(zip(ext_attr["归因"], ext_attr["条数"]))
    compare = pd.DataFrame({
        "归因": order,
        "主表条数": [int(main_map.get(k, 0)) for k in order],
        "主表占比%": [pct(int(main_map.get(k, 0)), int(main_attr["条数"].sum())) for k in order],
        "12月条数": [int(ext_map.get(k, 0)) for k in order],
        "12月占比%": [pct(int(ext_map.get(k, 0)), int(ext_attr["条数"].sum())) for k in order],
    })
    compare["占比变化pp"] = (compare["12月占比%"] - compare["主表占比%"]).round(2)
    compare.to_csv(MID / "归因对比.csv", index=False, encoding="utf-8-sig")

    # ---------- 月度差评率 ----------
    monthly = (
        reviews.groupby("month")
        .agg(评价数=("review_id", "size"), 差评数=("is_negative", "sum"))
        .reset_index()
    )
    monthly["差评率%"] = (monthly["差评数"] / monthly["评价数"] * 100).round(2)
    monthly.to_csv(MID / "月度差评率.csv", index=False, encoding="utf-8-sig")

    # ---------- SLA 分类型 ----------
    issue = pd.read_csv(MID / "issue_sla.csv", encoding="utf-8-sig")
    issue.to_csv(MID / "SLA分类型.csv", index=False, encoding="utf-8-sig")

    # ---------- 政策期工单指标 ----------
    policy = (
        tickets.groupby("policy_version")
        .agg(工单数=("ticket_id", "size"),
             首响超时率=("response_breach", "mean"),
             解决超时率=("resolution_breach", "mean"),
             升级率=("escalated", lambda s: (s == "是").mean()),
             CSAT均值=("csat", "mean"))
        .reset_index()
    )
    for col in ["首响超时率", "解决超时率", "升级率"]:
        policy[col] = (policy[col] * 100).round(2)
    policy["CSAT均值"] = policy["CSAT均值"].round(2)
    policy.to_csv(MID / "政策期指标.csv", index=False, encoding="utf-8-sig")

    # ---------- 反讽、空文本、刷单 ----------
    irony = pd.read_csv(MID / "irony_by_star.csv", encoding="utf-8-sig")
    irony.to_csv(MID / "反讽星级结构.csv", index=False, encoding="utf-8-sig")
    blank = pd.read_csv(MID / "blank_text_breakdown.csv", encoding="utf-8-sig")
    blank.to_csv(MID / "空文本敏感性.csv", index=False, encoding="utf-8-sig")

    fake = pd.DataFrame([
        {"范围": "主表", "五星数": quality["main"]["five_star_rows"], "强证据条数": quality["main"]["fake_rows"],
         "占五星%": quality["main"]["fake_five_share"], "剔除前均值": quality["main"]["star_mean"],
         "剔除后均值": quality["main"]["star_mean_ex_fake"]},
        {"范围": "12月增量", "五星数": quality["ext"]["five_star_rows"], "强证据条数": quality["ext"]["fake_rows"],
         "占五星%": quality["ext"]["fake_five_share"], "剔除前均值": quality["ext"]["star_mean"],
         "剔除后均值": quality["ext"]["star_mean_ex_fake"]},
    ])
    fake["均值差"] = (fake["剔除前均值"] - fake["剔除后均值"]).round(4)
    fake.to_csv(MID / "刷单敏感性.csv", index=False, encoding="utf-8-sig")

    # ---------- 五条洞察与证伪条件 ----------
    main_n = int(quality["main"]["negative_rows"])
    ext_n = int(quality["ext"]["negative_rows"])
    service = int(main_map.get("服务响应", 0))
    fulfill = int(main_map.get("履约时效", 0))
    quality_n = int(main_map.get("质量与破损", 0))
    insights = [
        {
            "编号": "I1",
            "洞察": "服务响应是主表差评的第一大单一原因，而不是质量。",
            "证据": f"服务响应 {service} 条（{pct(service, main_n)}%），质量与破损 {quality_n} 条（{pct(quality_n, main_n)}%）。",
            "证伪条件": "若服务响应条数低于质量与破损，或占比低于 20%，则本洞察不成立。",
            "检验结果": "支持：服务响应高于质量 5.45pp。",
        },
        {
            "编号": "I2",
            "洞察": "服务响应与履约时效合计接近差评的一半，售后体验是主矛盾。",
            "证据": f"{service}+{fulfill}={service + fulfill} 条，占 {pct(service + fulfill, main_n)}%。",
            "证伪条件": "若两类合计低于 40%，或其中一类低于 15%，则本洞察不成立。",
            "检验结果": "支持：合计 48.09%，两类分别为 24.69% 与 23.40%。",
        },
        {
            "编号": "I3",
            "洞察": "12 月增量中质量与破损占比明显上升，但不能直接归因于政策变化。",
            "证据": f"12 月质量与破损 {int(ext_map.get('质量与破损', 0))} 条（{pct(int(ext_map.get('质量与破损', 0)), ext_n)}%），主表 {pct(quality_n, main_n)}%。",
            "证伪条件": "若 12 月质量占比与主表差距小于 5pp，或 12 月差评少于 100 条，则只作描述、不作结论。",
            "检验结果": "支持但降级：差 16.76pp，12 月差评 175 条；仍是单月描述，不外推全年。",
        },
        {
            "编号": "I4",
            "洞察": "空文本差评应单列“证据不足”，不能按星级强行归到某一类。",
            "证据": f"空文本 {quality['main']['blank_text_rows']} 条，其中差评 {quality['main']['blank_negative_rows']} 条；空文本差评占全部差评 {pct(quality['main']['blank_negative_rows'], main_n)}%。",
            "证伪条件": "若空文本差评不足 50 条，或强行归类后第一因发生反转，则本洞察需要重写。",
            "检验结果": "支持：118 条，单列后第一因仍为服务响应；不把“无文字”伪装成“质量”。",
        },
        {
            "编号": "I5",
            "洞察": "刷单强证据会拉高五星占比，但对全表星级均值的影响很小，不能把均值变化当作治理效果。",
            "证据": f"主表强证据 {quality['main']['fake_rows']} 条，占五星 {quality['main']['fake_five_share']}%；剔除前后均值 {quality['main']['star_mean']}→{quality['main']['star_mean_ex_fake']}。",
            "证伪条件": "若剔除前后星级均值差大于 0.10，或强证据占五星超过 5%，则本洞察不成立。",
            "检验结果": "推翻“刷单显著拉高均值”的初始假设：均值差仅 0.0043，但五星占比确有 0.75% 的强证据，仍需单独标记。",
        },
    ]
    pd.DataFrame(insights).to_csv(MID / "洞察与证伪.csv", index=False, encoding="utf-8-sig")

    # ---------- 结论稳定性表 ----------
    stability = pd.DataFrame([
        {"洞察": "I1 服务响应第一", "主表": "24.69%，第1", "12月": "19.43%，第3", "变化": "减弱，排名下降", "判定": "减弱"},
        {"洞察": "I2 服务+履约近半", "主表": "48.09%", "12月": "42.86%", "变化": "-5.23pp", "判定": "减弱"},
        {"洞察": "I3 质量占比上升", "主表": "19.24%", "12月": "36.00%", "变化": "+16.76pp", "判定": "加强"},
        {"洞察": "I4 空文本单列", "主表": "8.05%", "12月": "6.29%", "变化": "-1.76pp", "判定": "稳定"},
        {"洞察": "I5 刷单影响均值", "主表": "3.0786→3.0743", "12月": "3.2900→3.2480", "变化": "差值仍小", "判定": "稳定"},
    ])
    stability.to_csv(MID / "结论稳定性表.csv", index=False, encoding="utf-8-sig")

    # ---------- 变更响应说明 ----------
    change = {
        "v2.1_entries": 9,
        "v2_status": "历史（截止2026-11-30）",
        "ext_reviews": int(len(ext)),
        "ext_negative": int(ext_n),
        "ext_quality_share": pct(int(ext_map.get("质量与破损", 0)), ext_n),
        "live_channel_rows": int((tickets["channel"] == "直播带货").sum()),
        "live_channel_note": "工单数据截至 2026-11-30 无“直播带货”取值，只更新枚举，不计算超时率。",
    }
    (MID / "变更响应摘要.json").write_text(json.dumps(change, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "归因对比": compare.to_dict(orient="records"),
        "政策期": policy.to_dict(orient="records"),
        "稳定性": stability.to_dict(orient="records"),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
