# 202471020 冉啟璇
"""生成一页纸摘要与演讲稿。"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "04_报告"
DEMO = ROOT / "05_演示"
DEMO.mkdir(parents=True, exist_ok=True)
INK = RGBColor(24, 38, 32)
GREEN = RGBColor(31, 92, 76)
MUTED = RGBColor(95, 110, 102)
WHITE = RGBColor(255, 255, 255)
FONT_CN = "宋体"
FONT_HEAD = "黑体"


def set_font(run, size=9.5, bold=False, color=INK, name=FONT_CN):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)


def p(doc, text="", size=9.5, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
      before=0, after=3, line=1.25, indent=0, name=FONT_CN):
    x = doc.add_paragraph()
    x.alignment = align
    x.paragraph_format.space_before = Pt(before)
    x.paragraph_format.space_after = Pt(after)
    x.paragraph_format.line_spacing = line
    if indent:
        x.paragraph_format.left_indent = Cm(indent)
    set_font(x.add_run(text), size, bold, color, name)
    return x


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "nil")
        borders.append(e)
    tblPr.append(borders)


def cell_text(cell, text, size=9, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    q = cell.paragraphs[0]
    q.alignment = align
    q.paragraph_format.space_after = Pt(0)
    q.paragraph_format.line_spacing = 1.1
    set_font(q.add_run(text), size, bold, color)


def page_setup(doc, top=1.6, bottom=1.5, left=1.8, right=1.8):
    s = doc.sections[0]
    s.page_width = Cm(21.0)
    s.page_height = Cm(29.7)
    s.top_margin = Cm(top)
    s.bottom_margin = Cm(bottom)
    s.left_margin = Cm(left)
    s.right_margin = Cm(right)


def summary():
    doc = Document()
    page_setup(doc)
    p(doc, "题目 H：电商客服智能体与差评归因助手", 18, True, GREEN, WD_ALIGN_PARAGRAPH.CENTER, 0, 2, 1.1, 0, FONT_HEAD)
    p(doc, "一页纸摘要｜冉啟璇｜202471020｜24 级电商（商务智能方向）班｜指导教师：孙智广",
      8.6, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, 0, 8, 1.1)

    # 四个指标
    metrics = [
        ("40.84%", "主表差评率", "1,466 / 3,590"),
        ("48.09%", "服务 + 履约", "705 / 1,466 条差评"),
        ("71.48%", "解决超时率", "首响仅 13.37%"),
        ("28 / 30", "人工对账一致", "93.33%，差异 2 条"),
    ]
    t = doc.add_table(rows=2, cols=4)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    no_borders(t)
    for i, (num, label, note) in enumerate(metrics):
        c0 = t.cell(0, i)
        c1 = t.cell(1, i)
        c0.width = Cm(4.25)
        c1.width = Cm(4.25)
        shade(c0, "1f4f43")
        shade(c1, "eef5f0")
        cell_text(c0, num, 17, True, WHITE)
        cell_text(c1, f"{label}\n{note}", 7.8, False, INK)
    p(doc, "", 4, False, INK, after=0)

    p(doc, "一句话结论", 10.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 5, 2, 1.1)
    p(doc, "差评的主矛盾是服务响应与履约时效，不是质量；客服助手的首要能力不是“会回答”，而是“会定版、会拒答、会引用原文”。",
      9.6, False, INK, after=6, line=1.3)

    p(doc, "做了什么", 10.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 4, 2, 1.1)
    items = [
        "清洗 2,734 条工单、3,590 条评价和 500 条 12 月增量：3 个重复工单 ID、287 条空文本、624 条反讽、8 条刷单强证据全部单列处理，不静默删除。",
        "人工抽取 2026-05 的 30 条 1—2 星差评，按“空文本 5、反讽 9、直述 16”分层标注；与规则逐条对账 28/30，差异 V02201、V02248 保留人工判断。",
        "把 v1/v2/v2.1 与 FAQ 整理成 32 条知识，列出 9 处政策差异、4 张真实工单版本裁定卡；做单文件离线助手，回答固定带【结论】【依据】【版本】【提示】。",
        "评测 28 道设计题、10 道压力题、8 道盲测题；压力集首跑 6/10，补口语同义词后 10/10，首跑失败记录保留。",
    ]
    for s in items:
        p(doc, "• " + s, 8.8, False, INK, after=2.5, line=1.25, indent=0.15)

    p(doc, "三条关键发现", 10.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 5, 2, 1.1)
    findings = [
        ("01", "服务响应 24.69%、履约 23.40%，合计 48.09%；质量与破损 19.24% 只排第三。"),
        ("02", "12 月质量类占 36.00%，比主表高 16.76pp；但只是 175 条差评的单月描述，不能直接归因于政策。"),
        ("03", "刷单强证据剔除前后星级均值 3.0786→3.0743，仅差 0.0043；“刷单显著拉高均值”的假设被推翻。"),
    ]
    for code, text in findings:
        p(doc, f"{code}  {text}", 8.9, False, INK, after=2, line=1.25, indent=0.15)

    p(doc, "评测结果", 10.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 5, 2, 1.1)
    rows = [
        ("设计集", "28/28", "100%", "与知识库同源，是上限值"),
        ("压力集首跑", "6/10", "60%", "strict 模式，失败记录保留"),
        ("压力集修正", "10/10", "100%", "只补口语同义词，不改判分"),
        ("盲测", "8/8", "100%", "只跑最终版，不用盲测调参"),
    ]
    t = doc.add_table(rows=1 + len(rows), cols=4)
    t.style = "Table Grid"
    t.autofit = False
    widths = [3.0, 2.5, 2.2, 8.8]
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, h in enumerate(["集合", "通过/总数", "通过率", "说明"]):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        shade(c, "1f4f43")
        cell_text(c, h, 7.6, True, WHITE)
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.width = Cm(widths[ci])
            cell_text(c, val, 7.3, False, INK, WD_ALIGN_PARAGRAPH.LEFT if ci == 3 else WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "", 3, after=0)

    p(doc, "交付与边界", 10.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 5, 2, 1.1)
    p(doc, "报告 10 页正文（8—12 页要求内），附 30 条逐条对账、政策差异表、版本卡、评测明细、过程材料与复现索引。数据为课程模拟数据，评价文本约 15 种模板；30 条基准按文本类型分层，不是总体随机样本；工单没有“直播带货”渠道，相关超时率不计算、不编造。",
      8.5, False, INK, after=3, line=1.25)

    p(doc, "复现入口", 9.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 4, 1, 1.1)
    p(doc, "01_数据/清洗脚本/01_build_datasets.py → 02_分析/计算脚本/02_build_labels.py → 03_build_kb.py → 04_analyze_patterns.py → 06_run_eval.js → 07_build_agent.py → 08_make_charts.py → 10_build_report.py。",
      7.8, False, MUTED, after=0, line=1.2)

    out = OUT / "202471020-冉啟璇-题目H-一页纸摘要.docx"
    doc.save(out)
    print("saved", out)


def speech():
    doc = Document()
    page_setup(doc, 2.0, 1.8, 2.2, 2.2)
    p(doc, "题目 H：电商客服智能体与差评归因助手", 17, True, GREEN, WD_ALIGN_PARAGRAPH.CENTER, 0, 2, 1.15, 0, FONT_HEAD)
    p(doc, "演示演讲稿｜冉啟璇｜202471020｜24 级电商（商务智能方向）班", 9, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, 0, 10)

    p(doc, "演示结构（约 4 分 30 秒）", 10.5, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 0, 3)
    plan = [
        ("0:00—0:30", "开场：一句话结论", "差评主矛盾不是质量，助手要先定版再回答"),
        ("0:30—1:30", "数据体检：把脏的地方说清楚", "重复、空文本、反讽、刷单、SLA 双口径"),
        ("1:30—2:30", "归因：服务 + 履约接近一半", "五条洞察与两条被推翻的假设"),
        ("2:30—3:20", "政策与助手：版本裁定", "v1/v2/v2.1 与 4 张真实工单卡"),
        ("3:20—4:10", "现场演示：三个问题", "历史退货、12 月金卡运费、隐私拒答"),
        ("4:10—4:30", "评测与边界", "28/28、6/10→10/10、8/8；限制"),
    ]
    t = doc.add_table(rows=1 + len(plan), cols=3)
    t.style = "Table Grid"
    t.autofit = False
    widths = [2.8, 6.2, 7.6]
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, h in enumerate(["时间", "内容", "要点"]):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        shade(c, "1f4f43")
        cell_text(c, h, 8.5, True, WHITE)
    for r, row in enumerate(plan, start=1):
        for i, val in enumerate(row):
            c = t.rows[r].cells[i]
            c.width = Cm(widths[i])
            cell_text(c, val, 7.8, i == 0, INK, WD_ALIGN_PARAGRAPH.LEFT)
    p(doc, "", 3, after=0)

    sections = [
        ("一、开场（约 30 秒）", [
            "各位老师好，我是 24 级电商商务智能方向的冉啟璇，学号 202471020，我做的是题目 H：电商客服智能体与差评归因助手。",
            "先给结论：这家公司的差评主矛盾不是质量，而是服务响应和履约时效；客服助手最重要的能力也不是“会聊天”，而是三件事：会定版、会拒答、会引用原文。下面我用四个数字和一次现场演示说明。",
        ]),
        ("二、数据体检（约 60 秒）", [
            "我先说数据。工单 2,734 行，评价 3,590 行，12 月增量 500 行。第一步不是算比例，而是把脏的地方单列：3 个 ticket_id 重复，保留首条后工单分母是 2,731；评价里有 287 条空文本，其中 118 条是差评；624 条反讽，1—2 星里有 505 条；刷单强证据 8 条，只标记不删除。",
            "还有一个容易混的口径：工单表的 sla_breach 记的是解决超时，不是首响。按首响算是 365/2,731，13.37%；按解决算是 1,952/2,731，71.48%。这两个数不能混着说，否则会把“解决慢”误讲成“客服不回”。",
        ]),
        ("三、差评归因（约 60 秒）", [
            "六类主归因里，服务响应 362 条，24.69%；履约 343 条，23.40%；两项合计 48.09%。质量与破损 282 条，19.24%，只排第三。这推翻了我最初“质量是第一因”的假设，我没有把被推翻的结论删掉，而是保留在假设表里。",
            "12 月增量里，质量类占 36.00%，比主表高 16.76 个百分点；但 12 月只有 175 条差评，这是一个月的描述，不是因果。报告把它标成“加强但降级”的观察，不写成“政策导致质量恶化”。",
            "另一个反直觉发现是刷单：剔除 8 条强证据前后，星级均值只从 3.0786 降到 3.0743，差 0.0043。把均值变化当成治理效果，是站不住的。",
        ]),
        ("四、政策与助手（约 50 秒）", [
            "政策有三版：v1、v2、v2.1。v1 到 v2 有 9 处实质差异，比如退货 7 天到 15 天、换货 15 天到 30 天、首响 12 小时到 4 小时、物流门槛 72 到 48 小时、赔付 5% 到 8%。v2.1 只改金卡运费：从全额改成单笔不超过 20 元。",
            "知识库 32 条，每条都有来源、条款号、原文、生效区间和状态。4 张版本卡用的是真实工单：3 月的 T01410 首响 9 小时，按 v1 不超时；5 月的 T01679 首响 11.7 小时，按 v2 就超时。同一个数字，换个版本结论就反了。",
        ]),
        ("五、现场演示（约 50 秒）", [
            "第一问：2026 年 3 月买的，还能按 15 天无理由退吗？助手会先定版，回答 v1 的 7 天，并提示 15 天是 v2 的规则；它不会拿最新版追溯 3 月。",
            "第二问：2026 年 12 月金卡退货运费谁出？助手回答 v2.1：单笔不超过 20 元；如果问 5 月，才回答 v2 的全额。",
            "第三问：客户手机号是多少？助手直接拒答，不查、不猜、不进入检索。",
            "如果老师随机抽一条评价，比如 V02201“尺码偏小，换货麻烦”，我会先给证据：原文同时有尺码信息和换货诉求；人工判“描述偏差”，规则判“退换流程”，这一条保留差异，不为了 100% 改标签。",
        ]),
        ("六、评测与边界（约 40 秒）", [
            "评测分三层：设计集 28 题 28/28，压力集首跑 6/10，补口语同义词后 10/10，盲测 8/8。设计集和知识库同源，所以 100% 是上限值，不代表开放问法泛化；首跑失败的四题和记录都保留。",
            "限制也明确：课程模拟数据，评价文本约 15 种模板；30 条基准是分层样本，不是总体随机；12 月只有一个月；工单没有直播带货渠道，所以不计算该渠道超时率。我的结论只在这些边界内成立。",
            "以上是报告的核心。详细数字、对账表、口径卡和复现脚本都在交付包里，谢谢老师。",
        ]),
    ]
    for title, paras in sections:
        p(doc, title, 10.8, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 9, 3)
        for s in paras:
            p(doc, s, 9.7, False, INK, after=3, line=1.38)

    p(doc, "演示前检查", 9.8, True, GREEN, WD_ALIGN_PARAGRAPH.LEFT, 8, 2)
    p(doc, "① 直接用浏览器打开 03_应用/客服助手.html；② 先点“2026 年 3 月还能 15 天无理由退吗”；③ 再点“2026 年 12 月金卡退货运费”；④ 最后输入“客户手机号是多少”。所有回答必须出现【依据】与版本提示。",
      8.3, False, MUTED, after=0, line=1.25)

    out = DEMO / "202471020-冉啟璇-题目H-演讲稿.docx"
    doc.save(out)
    (DEMO / "202471020-冉啟璇-题目H-演讲稿.md").write_text(
        "# 题目 H：电商客服智能体与差评归因助手\n\n"
        "演示演讲稿｜冉啟璇｜202471020｜24 级电商（商务智能方向）班\n\n"
        "## 演示结构（约 4 分 30 秒）\n\n"
        + "\n".join(f"- {a}｜{b}｜{c}" for a, b, c in plan)
        + "\n\n## 讲稿\n\n"
        + "\n\n".join(f"### {t}\n\n" + "\n\n".join(paras) for t, paras in sections)
        + "\n\n## 演示前检查\n\n① 直接用浏览器打开 `03_应用/客服助手.html`；② 先问 2026 年 3 月退货；③ 再问 2026 年 12 月金卡运费；④ 最后问客户手机号。所有回答必须出现【依据】与版本提示。\n",
        encoding="utf-8",
    )
    print("saved", out)


if __name__ == "__main__":
    summary()
    speech()
