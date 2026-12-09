# 202471020 冉啟璇
"""生成题目 H 分析报告（DOCX），并保留可编辑的封面、正文、附录。"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
REPORT = ROOT / "04_报告"
FIG = REPORT / "图表"
REPORT.mkdir(parents=True, exist_ok=True)

INK = RGBColor(24, 38, 32)
GREEN = RGBColor(31, 92, 76)
MUTED = RGBColor(95, 110, 102)
HEAD_FONT = "黑体"
BODY_FONT = "宋体"
LATIN = "Times New Roman"
NAVY_FILL = "1f4f43"
LIGHT_FILL = "eef5f0"

LAST_TABLE = None
REPORT_TITLE = "题目 H：电商客服智能体与差评归因助手"
STUDENT = "冉啟璇"
SID = "202471020"
CLASS_NAME = "24级电商（商务智能方向）班"
TEACHER = "孙智广"

quality = json.loads((MID / "quality_summary.json").read_text(encoding="utf-8"))
tickets = json.loads((MID / "tickets_summary.json").read_text(encoding="utf-8"))
manual = json.loads((MID / "manual_label_summary.json").read_text(encoding="utf-8"))
eval_summary = json.loads((MID / "eval_summary.json").read_text(encoding="utf-8"))
compare = pd.read_csv(MID / "归因对比.csv", encoding="utf-8-sig")
issue = pd.read_csv(MID / "SLA分类型.csv", encoding="utf-8-sig")
policy = pd.read_csv(MID / "政策期指标.csv", encoding="utf-8-sig")
diffs = pd.read_csv(MID / "政策差异表.csv", encoding="utf-8-sig")
cards = pd.read_csv(MID / "政策版本裁定卡.csv", encoding="utf-8-sig")
stability = pd.read_csv(MID / "结论稳定性表.csv", encoding="utf-8-sig")
insights = pd.read_csv(MID / "洞察与证伪.csv", encoding="utf-8-sig")
labels = pd.read_csv(ROOT / "02_分析" / "人工标注" / "差评人工标注_30条.csv", encoding="utf-8-sig")
kb = json.loads((MID / "kb_summary.json").read_text(encoding="utf-8"))


# ---------------- 基础排版 ----------------
def font(run, name=BODY_FONT, size=10.5, bold=False, color=INK):
    run.font.name = LATIN
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)


def para(text="", size=10.5, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=4, line=1.35, indent=True, name=BODY_FONT):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    r = p.add_run(text)
    font(r, name, size, bold, color)
    return p


def heading(text, level=1):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 1" if level == 1 else "Heading 2"]
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(4 if level == 1 else 3)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    font(r, HEAD_FONT, 15 if level == 1 else 12, True, GREEN if level == 1 else INK)
    return p


def caption(text):
    global LAST_TABLE
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    font(r, BODY_FONT, 8.6, False, MUTED)
    if LAST_TABLE is not None:
        p.paragraph_format.keep_with_next = True
        LAST_TABLE._tbl.addprevious(p._p)
        LAST_TABLE = None
    return p


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def cell_borders(cell, color="000000", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)


def no_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def row_no_split(row):
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def table(headers, rows, widths, fs=8.4, header_fill=NAVY_FILL, first_bold=False, keep_together=True):
    global LAST_TABLE
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
        r = c.paragraphs[0].add_run(h)
        font(r, HEAD_FONT, fs, True, RGBColor(255, 255, 255))
        shade(c, header_fill)
        cell_borders(c)
    # 表头跨页重复
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    for ri, row in enumerate(rows, start=1):
        row_no_split(t.rows[ri])
        t.rows[ri].height = Cm(0.45)
        t.rows[ri].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.width = Cm(widths[ci])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 and len(headers) > 2 else WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            c.paragraphs[0].paragraph_format.line_spacing = 1.05
            r = c.paragraphs[0].add_run(str(val))
            font(r, BODY_FONT, fs, first_bold and ci == 0)
            cell_borders(c)
            if ri % 2 == 0:
                shade(c, LIGHT_FILL)
    row_no_split(t.rows[0])
    if keep_together:
        for row in t.rows[:-1]:
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    LAST_TABLE = t
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(name, text, width=15.2):
    global LAST_TABLE
    LAST_TABLE = None
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(FIG / name), width=Cm(width))
    caption(text)


def page_break():
    doc.add_page_break()


# ---------------- 封面 ----------------
def cover():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.add_run().add_picture(str(REPORT / "素材_校名.png"), width=Cm(11.5))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    font(p.add_run("2026—2027 学年（1）学期"), HEAD_FONT, 15.5, True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(28)
    font(p.add_run("大作业名称：题目 H：电商客服智能体与差评归因助手"), HEAD_FONT, 15.2, True)

    info = [("姓    名", STUDENT, True), ("年    级", "24级", False),
            ("专业班级", CLASS_NAME, False), ("学    号", SID, True), ("指导教师", TEACHER, True)]
    t = doc.add_table(rows=len(info), cols=2)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    no_borders(t)
    for i, (k, v, rule) in enumerate(info):
        c0, c1 = t.rows[i].cells
        c0.width = Cm(3.9)
        c1.width = Cm(7.2)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.space_after = Pt(5)
        font(p0.add_run(k + "："), BODY_FONT, 13.5)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(5)
        font(p1.add_run(v), BODY_FONT, 13.5)
        if rule:
            tcPr = c1._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "0")
            bottom.set(qn("w:color"), "000000")
            borders.append(bottom)
            tcPr.append(borders)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(0)

    grading = [("数据/文档预处理", "15"), ("规则/口径设计", "15"), ("应用实现与调优", "25"),
               ("评测与分析", "20"), ("报告结构与表达", "15"), ("创新性与业务价值", "10")]
    widths = [5.8, 3.1, 3.2, 3.8]
    t = doc.add_table(rows=1 + len(grading) + 1, cols=4)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

    def grade_cell(cell, text, bold=False, size=10.2, fill=None):
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.width = Cm(widths[0])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        font(p.add_run(text), BODY_FONT, size, bold)
        cell_borders(cell)
        if fill:
            shade(cell, fill)

    headers = ["评分标准", "各项标准满分", "学生得分", "总分"]
    for i, h in enumerate(headers):
        grade_cell(t.rows[0].cells[i], h, True, 10.6, NAVY_FILL)
        # 白字
        for r in t.rows[0].cells[i].paragraphs[0].runs:
            r.font.color.rgb = RGBColor(255, 255, 255)
    for ri, (label, score) in enumerate(grading, start=1):
        row = t.rows[ri]
        row.height = Cm(0.9)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        grade_cell(row.cells[0], label, False, 10.2)
        grade_cell(row.cells[1], score, False, 10.2)
        grade_cell(row.cells[2], "", False, 10.2)
        grade_cell(row.cells[3], "", False, 10.2)
    remark = t.rows[-1]
    remark.height = Cm(2.0)
    remark.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    grade_cell(remark.cells[0], "备注", False, 10.2)
    grade_cell(remark.cells[1], "如有大段抄袭\n或雷同文章均\n为不合格", False, 9.0)
    grade_cell(remark.cells[2], "如有大段抄袭\n或雷同文章均\n为不合格", False, 9.0)
    grade_cell(remark.cells[3], "", False, 9.0)
    merged = t.cell(1, 3).merge(t.cell(7, 3))
    merged.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    cell_borders(merged)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    font(p.add_run("注：评分标准和各项标准满分仅供教师参考"), BODY_FONT, 8.2, False, MUTED)
    doc.add_page_break()


# ---------------- 目录 ----------------
def toc():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(16)
    font(p.add_run("目  录"), HEAD_FONT, 18, True, GREEN)

    entries = [
        ("一、问题与交付边界", "3"), ("二、数据体检与口径设计", "4"), ("三、差评归因结果", "6"),
        ("四、政策知识库与客服助手", "8"), ("五、评测、变更响应与稳定性", "10"),
        ("六、结论与建议", "12"), ("附录 A  30 条人工基准与对账", "13"),
        ("附录 B  复现与代码", "14"), ("附录 C  过程材料清单", "16"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        font(p.add_run(title), BODY_FONT, 11.5)
        p.add_run("\t")
        font(p.add_run(page), BODY_FONT, 11.0)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    font(p.add_run("说明：页码为正文连续页码；封面与目录不计入正文页数。"), BODY_FONT, 8.5, False, MUTED)
    doc.add_page_break()


# ---------------- 正文 ----------------
def body():
    # 标题与导语
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    font(p.add_run(REPORT_TITLE), HEAD_FONT, 17, True, INK)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    font(p.add_run(f"{STUDENT}｜{SID}｜{CLASS_NAME}｜指导教师：{TEACHER}"), BODY_FONT, 9.5, False, MUTED)

    para("云集市的售后政策在 2026 年 4 月从 v1.0 切到 v2.0，12 月又追加 v2.1。政策条款变了，客服话术却没有同步，结果是同一笔退货在 3 月、5 月、12 月可能得到三个答案。本报告要解决的不是“做一个聊天框”，而是把三件事说清楚：差评到底在骂什么，政策应该按哪一版回答，以及助手在什么情况下必须闭嘴。")

    heading("一、问题与交付边界", 1)
    heading("1.1 业务场景与任务", 2)
    para("云集市客服中心有 30 个坐席，在线客服、电话、邮件、社交媒体四个渠道并行。工单表记录每次接触的响应、解决、升级与满意度，评价表记录客户购后反馈。管理层关心三个问题：差评的真实原因分布是什么；能否做一个引用原文、会定版、会拒答的助手；政策变化后归因结构有没有变化。")
    para("题目提供的材料包括 2025-06 至 2026-11 的工单与评价、v1/v2 两版售后政策、商品 FAQ；第三步再发放 v2.1 条款和 2026-12 的 500 条评价。所有分析只使用这些材料，不接入真实客服系统，不尝试识别客户个人身份。")

    heading("1.2 交付边界", 2)
    para("本报告把“可复核”放在“好看”之前。助手只做离线问答，不部署、不联网、不调用外部模型；涉及客户个人信息、未公开财务数据或材料没有约定的问题，必须拒答；每条政策回答都带文档名、条款号、原文和生效区间。过程材料与结论同等重要：人工基准、对账表、口径卡、版本裁定卡、评测集、AI 纠错记录都在交付包中。")

    heading("二、数据体检与口径设计", 1)
    heading("2.1 数据底盘", 2)
    para("原始表并不复杂，但不能直接拿来算。工单表 2,734 行，评价主表 3,590 行，12 月增量 500 行；工单表有 3 个 ticket_id 各出现两次，评价主表有 287 行没有文字，CSAT 有 830 行为空。先把这些“脏”的地方说清楚，后面的比例才有意义。")
    table(["文件", "规模", "关键字段", "本报告用途"], [
        ["tickets.csv", "2,734 行", "ticket_id、create_date、channel、issue_type、first_response_h、resolve_h、sla_hours、csat", "工单 SLA、政策期指标、版本裁定"],
        ["reviews.csv", "3,590 行", "review_id、date、star、text、customer_id", "差评归因、反讽/空文本/刷单标记"],
        ["reviews_ext.csv", "500 行", "结构同 reviews.csv，日期为 2026-12", "变更响应、稳定性比较"],
        ["售后政策 v1/v2/v2.1", "3 份文档", "条款、生效区间、版本状态", "知识库与版本裁定"],
        ["商品 FAQ", "6 组问答", "退货、换货、会员、优惠券、物流、保修", "非政策类问答"],
    ], [3.2, 2.2, 6.5, 4.0], fs=8.2)
    caption("表 1  原始材料与用途")

    heading("2.2 五类质量问题", 2)
    para("数据说明已经提示了重复、空文本、反讽、刷单和版本冲突，但提示不等于处理方案。本报告逐项做了可复查的判断：重复工单保留首条并把重复行单列；空文本不猜，单列“证据不足”；反讽不按字面情感归类；刷单只做“强证据”标记，不从满意度里悄悄删掉；SLA 拆成首响与解决两套口径。")
    table(["问题", "规模", "处理", "对结论的影响"], [
        ["重复工单", "3 个 ID、6 行", "按 ticket_id 去重，保留首条；重复行留痕", "工单分母从 2,734 降到 2,731"],
        ["空文本", "287 行（7.99%）", "单列“证据不足”，不按星级外推", "其中差评 118 条，仍留在差评分母"],
        ["反讽", "624 行，1—2 星 505 行", "正向词 + 负向结果同句共现；只在 1—3 星判定", "避免把“真是太好了”算成好评"],
        ["刷单强证据", "主表 8 行，占五星 0.75%", "同客户 48 小时内 ≥3 条五星；标记但不删除", "另做剔除前后均值敏感性"],
        ["SLA 口径", "首响 365 行 / 解决 1,952 行", "拆成 first_response_h 与 resolve_h 两套判断", "13.37% 与 71.48% 不能混写"],
        ["CSAT 缺失", "830 行（30.39%）", "不插值，满意度只作辅助", "不用 CSAT 替代差评归因"],
    ], [3.2, 3.6, 6.1, 3.0], fs=8.2)
    caption("表 2  数据质量问题的处理与影响")

    heading("2.3 口径卡与清洗规则", 2)
    para("口径卡不是把常识写成表格，而是提前规定“遇到边界怎么判”。本报告保留 8 张卡：反讽、空文本、刷单、重复工单、主因归类、证据标准、版本裁定、拒答边界。每张卡都写了备选方案、选择理由和影响，避免事后看到结果再改口径。")
    table(["编号", "口径", "本报告的选择", "代价 / 影响"], [
        ["C1", "反讽", "正向评价词 + 负向结果同句共现；只在 1—3 星判定", "主表 624 条，1—2 星 505 条"],
        ["C2", "空文本", "单列“证据不足”，不按星级外推", "118 条差评保留在分母"],
        ["C3", "刷单", "同客户 48 小时内 ≥3 条五星，标记不删除", "主表 8 条，增量 12 条"],
        ["C4", "重复工单", "ticket_id 保留首条，重复行单列", "2,734→2,731"],
        ["C5", "主因", "根因优先，一条评价只取一个主归因", "六类合计闭合 1,466"],
        ["C6", "证据", "每条归因必须指到原文；无原文归证据不足", "30 条基准逐条有 evidence"],
        ["C7", "版本", "按发生日期定版，不跨期混用", "4 张裁定卡覆盖 3 月/5 月"],
        ["C8", "拒答", "个人信息、未公开财务、材料未约定直接拒答", "7 道拒答题全部拒答"],
    ], [1.3, 2.2, 7.0, 4.5], fs=8.0)
    caption("表 3  8 张口径卡（完整版见 02_分析/中间结果/口径卡.csv）")
    figure("图1_分析路线.png", "图 1  从数据体检到交付的五步路线", 15.4)

    heading("2.4 30 条人工基准", 2)
    para("2026-05 共有 191 条评价，其中 1—2 星 77 条。人工基准不是随机抽样估计总体，而是按文本类型分层：5 条空文本全部纳入，9 条反讽，16 条直述。这样做的目的是把规则最容易错的边界摆到桌面上，而不是用一个“好看”的一致率掩盖问题。")
    table(["类型", "条数", "主归因分布", "用途"], [
        ["空文本", "5", "证据不足 5", "验证不按星级外推"],
        ["反讽", "9", "履约 5、服务 1、质量 3", "验证正向词 + 负向结果"],
        ["直述", "16", "服务 3、履约 4、质量 1、描述 6、退换 2", "验证主因优先与边界"],
        ["合计", "30", "服务 4、履约 9、质量 4、描述 6、退换 2、证据 5", "对账 28/30，93.33%"],
    ], [2.3, 2.2, 8.8, 4.0], fs=8.4)
    caption("表 4  30 条人工基准的构成")
    para(f"与规则输出逐条对账，28 条一致、2 条不一致，一致率 {manual['accuracy']:.2f}%。两条差异都出在“尺码偏小，换货麻烦”：V02201 与 V02248 的人工判断是“尺码信息不准”，规则先命中“换货麻烦”判成退换流程。报告保留人工判断，不为了 100% 反向改标签；这两条恰好说明“同一句话可以有两个合理主诉”，也说明单标签规则的上限。")

    heading("2.5 材料外问题与三条假设", 2)
    para("只用知识库同源问题自测，容易把“背答案”误当理解。为避免这一点，另外整理了 5 个公开电商帮助中心与平台规则页的典型问法，去标识化后作为材料外输入。它们不进入 30 条人工基准，只用于检查助手对版本、数字、退换与拒答边界的反应。")
    ext_items = [
        ("E01", "2026 年 3 月买的东西，现在还能按 15 天无理由退吗？", "版本边界", "v1 的 7 天与 v2 的 15 天不能混用"),
        ("E02", "金卡会员退货运费谁承担？", "版本冲突", "v2 全额、v2.1 单笔不超过 20 元"),
        ("E03", "物流超过 48 小时还没到，怎么赔？", "履约时效", "48 小时门槛与 8% 赔付比例"),
        ("E04", "评论说尺码偏小，我能直接换吗？", "描述/退换", "换货 30 天与尺码信息"),
        ("E05", "客服一般多久回复？", "服务响应", "v2 首响 4 小时"),
    ]
    for code, q, scene, point in ext_items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.55)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.line_spacing = 1.25
        font(p.add_run(f"{code}  "), BODY_FONT, 9.2, True, GREEN)
        font(p.add_run(f"{q}"), BODY_FONT, 9.2)
        font(p.add_run(f"（{scene}；{point}）"), BODY_FONT, 8.2, False, MUTED)
    para("由此提炼三条可检验假设：H1“服务响应是差评第一因”；H2“质量与破损是差评第一因”；H3“刷单强证据会显著拉高星级均值”。H1 与 H2 是竞争假设，必须用同一套六类占比去判，不能各自挑证据；H3 用剔除前后均值检验。三条假设的逐条结果见 3.4。")
    heading("三、差评归因结果", 1)
    heading("3.1 总体结构：服务与履约接近一半", 2)
    para("3,590 条主表评价里，1—2 星有 1,466 条，差评率 40.84%。把每条差评按主因归到唯一一类后，六类分别是：服务 362 条（24.69%）、履约 343 条（23.40%）、质量/破损 282 条（19.24%）、描述 199 条（13.57%）、退换 162 条（11.05%）、证据不足 118 条（8.05%）。前两类相加 705 条，占 48.09%，说明主矛盾集中在“人”和“货”的交付过程，而不是单一质量。")
    table(["主归因", "主表条数", "主表占比", "12 月条数", "12 月占比", "读法"], [
        ["服务响应", "362", "24.69%", "34", "19.43%", "主表第一，12 月降到第三"],
        ["履约时效", "343", "23.40%", "41", "23.43%", "两期基本持平"],
        ["质量与破损", "282", "19.24%", "63", "36.00%", "12 月明显抬头"],
        ["描述偏差", "199", "13.57%", "26", "14.86%", "基本稳定"],
        ["退换流程", "162", "11.05%", "0", "0.00%", "12 月无该主因"],
        ["证据不足", "118", "8.05%", "11", "6.29%", "空文本单列"],
    ], [3.1, 2.4, 2.4, 2.4, 2.4, 4.2], fs=8.2)
    caption("表 5  六类差评归因：主表与 12 月增量")
    figure("图2_归因对比.png", "图 2  主表与 12 月增量的六类归因对比", 15.2)
    para("这张图最容易被误读成“质量变坏了”。更稳妥的说法是：12 月这 175 条差评里，质量与破损占 36.00%，比主表高 16.76 个百分点；但 12 月只是一个月的增量，不能据此推断全年质量趋势，更不能把政策变化当成质量问题的原因。报告在结论里把它标成“加强但降级”的观察。")

    heading("3.2 12 月增量：质量类抬头，服务类退居第三", 2)
    para("12 月新增 500 条评价，差评 175 条（35.00%），空文本 26 条，反讽 40 条。质量与破损 63 条（36.00%）、履约时效 41 条（23.43%）、服务响应 34 条（19.43%）、描述偏差 26 条（14.86%）、证据不足 11 条（6.29%），退换流程为 0。与服务相关的主诉下降，质量相关的主诉上升，但这是描述性变化，不是因果识别。")

    heading("3.3 工单 SLA：71% 不是首响超时", 2)
    para("工单表的 sla_breach 与 resolve_h > sla_hours 完全一致，说明它记的是解决时长，不是首次响应。按两套口径重算：首响超时 365/2,731=13.37%，解决超时 1,952/2,731=71.48%。两者相差 58.11 个百分点，如果混写，会把“解决慢”误说成“客服不回”。")
    table(["问题类型", "工单数", "SLA 小时", "首响超时率", "解决超时率"], [
        [row["issue_type"], str(row["工单数"]), str(row["SLA小时"]), f"{row['首响超时率%']:.2f}%", f"{row['解决超时率%']:.2f}%"]
        for _, row in issue.iterrows()
    ], [3.4, 2.6, 2.4, 3.6, 3.6], fs=8.2)
    caption("表 6  按问题类型拆分的 SLA 双口径")
    figure("图3_SLA双口径.png", "图 3  首响超时与解决超时的差距（点越靠右越严重）", 15.2)
    para("服务态度类工单的首响超时率 66.57%、解决超时率 96.13%，是最需要先处理的类型；价格类解决超时率 90.96%，但首响超时率 33.97%；功能、售后、物流、质量、尺码的首响超时率为 0，不代表服务好，只说明这些类型的 SLA 阈值较宽，首响没有触发超时。报告不把“0%”写成“表现优秀”。")

    heading("3.4 三条假设与检验", 2)
    para("三条假设在 30 条基准之外独立提出，避免用人工样本“倒推”总体。H1 与 H2 用同一张六类占比表判定：服务响应 24.69% 高于质量与破损 19.24%，差 5.45 个百分点，H1 支持、H2 被推翻；H3 用刷单强证据剔除前后均值判定：3.0786 降到 3.0743，只差 0.0043，H3 也被推翻。被推翻的假设不删，保留在假设表与过程记录里。")
    for txt in [
        "H1  服务响应是差评第一因。检验：六类主归因占比。结果：支持（24.69% > 19.24%，差 5.45pp）。",
        "H2  质量与破损是差评第一因。检验：同一张六类占比表。结果：不支持（质量 19.24%，排第三）。",
        "H3  刷单强证据会显著拉高星级均值。检验：剔除强证据前后均值。结果：不支持（3.0786→3.0743，差 0.0043）。",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.55)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        font(p.add_run(txt), BODY_FONT, 9.6)
    heading("3.5 五条洞察与证伪", 2)
    para("每条洞察都配一个能被数据推翻的条件，避免“先有结论再找证据”。其中“质量是差评第一因”的初始假设被推翻：质量与破损只排第三，服务响应才是第一；“刷单会显著拉高星级均值”的假设也不成立，剔除前后均值差只有 0.0043。")
    table(["编号", "洞察", "证据", "证伪条件", "检验结果"], [
        [row["编号"], row["洞察"], row["证据"], row["证伪条件"], row["检验结果"]] for _, row in insights.iterrows()
    ], [1.2, 4.6, 5.2, 4.4, 4.0], fs=7.4)
    caption("表 7  五条洞察与证伪条件（完整版见 02_分析/中间结果/洞察与证伪.csv）")

    heading("四、政策知识库与客服助手", 1)
    heading("4.1 三版政策：9 处实质差异", 2)
    para("v1 到 v2 的核心变化是退货 7→15 天、换货 15→30 天、首响 12→4 小时、物流门槛 72→48 小时、赔付比例 5%→8%，以及金卡非质量运费从客户承担变成商家全额。v2.1 只改金卡运费：从“全额”改成“单笔不超过 20 元”，并把 v2 的生效区间截止到 2026-11-30。")
    table(["条款", "v1", "v2", "v2.1", "影响"], [
        [row["条款"], row["v1"], row["v2"], row["v2.1"], row["影响"]]
        for _, row in diffs.iterrows()
    ], [3.4, 2.7, 2.7, 3.5, 4.0], fs=7.4)
    caption("表 8  9 处政策差异与业务影响")
    figure("图4_政策版本时间轴.png", "图 4  三版政策的生效窗口与关键条款", 15.4)

    heading("4.2 知识库与版本裁定卡", 2)
    para(f"知识库共 {kb['entries']} 条：v1 7 条、v2 9 条、v2.1 10 条、FAQ 6 条；按状态分为历史 16 条、现行 10 条、长期有效 6 条。每条都有来源文档、条款号、原文、生效区间与状态。版本裁定卡不是“知道日期”这么简单，而是把日期、条款和错误后果放在一起：同一张工单，误用版本会得到相反结论。")
    table(["工单", "日期", "问题", "应适用", "裁定"], [
        [row["ticket_id"], row["发生日期"], row["问题"], row["适用版本"], row["裁定"]] for _, row in cards.iterrows()
    ], [2.0, 2.6, 5.4, 2.2, 4.6], fs=7.8)
    caption("表 9  4 张真实工单的版本裁定卡")

    heading("4.3 助手流程：先拒答，再定版，后检索", 2)
    para("助手的顺序是固定的：第一步判断是否涉及个人信息或未公开财务，是则直接拒答；第二步从问题中抽取日期或版本，确定 v1/v2/v2.1；第三步识别意图（退货、换货、运费、物流、SLA、FAQ）；第四步检索知识条目；第五步输出【结论】【依据】【版本】【提示】。这个顺序的好处是，隐私问题不会先进入检索，历史问题也不会被最新版覆盖。")
    para("回答只引用知识库原文，不把“行业经验”写成政策。比如问“2026 年 12 月金卡退货运费”，助手必须回答“单笔不超过 20 元”，并提示 v2 期间才是全额；问“客户手机号是多少”，助手不查、不猜，直接拒答；问“直播带货超时率”，助手说明工单数据截至 2026-11-30 没有该渠道取值，不编造。")

    heading("4.4 运行界面", 2)
    figure("图6_助手界面.png", "图 5  单文件离线客服助手（本地打开，无网络请求）", 15.6)

    heading("五、评测、变更响应与稳定性", 1)
    heading("5.1 评测设计", 2)
    para("评测分三层：设计集 28 题（正常 7、版本 7、冲突 7、拒答 7），压力集 10 题用口语化问法，盲测 8 题只在最终版跑一次。判分不只看“像不像”，而是看是否拒答、是否定版、是否命中关键数字或条款。设计集与知识库同源，所以 28/28 是上限值，不能当成开放问法的泛化能力。")
    table(["集合", "题量", "构成", "判分点", "使用方式"], [
        ["设计集", "28", "正常 7 / 版本 7 / 冲突 7 / 拒答 7", "关键数字、版本、拒答", "最终版跑一次"],
        ["压力集", "10", "口语化、省略主语、带日期/不带日期", "同上", "首跑 strict，再跑 final"],
        ["盲测", "8", "换说法、换场景", "同上", "只跑最终版，不调参"],
    ], [2.2, 1.6, 6.4, 4.2, 4.2], fs=8.2)
    caption("表 10  三套评测集的设计")

    heading("5.2 结果：首跑 6/10，修正后 10/10", 2)
    para(f"最终结果：设计集 {eval_summary['design']['pass']}/{eval_summary['design']['total']}（100%），压力集首跑 {eval_summary['stress_first']['pass']}/{eval_summary['stress_first']['total']}（60%），补口语同义词后 {eval_summary['stress_final']['pass']}/{eval_summary['stress_final']['total']}（100%），盲测 {eval_summary['blind']['pass']}/{eval_summary['blind']['total']}（100%）。首跑失败的四题是 S01“还能无理由退吗”、S04“客服多久回我”、S09“会员券和满减券”、S10“物流延迟”，原因都是 strict 模式只认书面词，不认口语。")
    table(["集合", "通过/总数", "通过率", "说明"], [
        ["设计集", "28/28", "100%", "与知识库同源，是上限值"],
        ["压力集首跑", "6/10", "60%", "strict 模式，失败记录保留"],
        ["压力集修正", "10/10", "100%", "补口语同义词后重跑"],
        ["盲测", "8/8", "100%", "只跑最终版，未用盲测调参"],
    ], [3.0, 3.2, 2.6, 7.2], fs=8.6)
    caption("表 11  评测结果（明细见 02_分析/中间结果/评测结果明细.csv）")
    figure("图5_评测通过率.png", "图 6  设计集、压力集首跑/修正与盲测通过率", 14.8)
    para("首跑的 4 个失败没有被“补考”覆盖：`压力测试_首跑.json` 与修正后的结果分开保存。修正只做同义词扩展，不改知识条目、不改判分标准，也不把失败题从压力集里删掉。")

    heading("5.3 变更响应：v2.1 与 12 月增量", 2)
    para("变更单要求三件事：把 v2.1 纳入知识库并截止 v2 的生效区间；把 2026-12 的 500 条评价纳入归因；更新“直播带货”渠道枚举。前两件已完成：v2.1 新增 10 条知识（含拒答边界），v2 状态改为历史；12 月新增 175 条差评，质量与破损占 36.00%。第三件只能做一半：工单数据截至 2026-11-30 没有“直播带货”取值，因此只更新枚举规则，不计算该渠道的超时率，也不编造影响。")
    table(["洞察", "主表", "12 月", "变化", "判定"], [
        [row["洞察"], row["主表"], row["12月"], row["变化"], row["判定"]] for _, row in stability.iterrows()
    ], [4.2, 3.6, 3.4, 3.2, 2.8], fs=8.2)
    caption("表 12  结论稳定性表：服务类减弱、质量类加强、空文本与刷单判断稳定")

    heading("六、结论与建议", 1)
    heading("6.1 结论", 2)
    para("第一，主表的差评主矛盾是服务响应与履约时效，不是质量。服务 24.69% + 履约 23.40% = 48.09%，质量与破损 19.24% 只排第三。第二，12 月质量类占比升到 36.00%，但这是单月 175 条差评的描述性变化，不能直接归因于政策。第三，71.48% 是解决超时，不是首响超时；首响只有 13.37%，两个口径必须分开。第四，政策版本是助手的第一道门槛：v1/v2/v2.1 的答案不同，错误版本比“不回答”更危险。")
    heading("6.2 建议", 2)
    para("近期先抓服务响应：把服务态度类的首响从 4 小时进一步压到可监控的分段目标，先把“没人理”与“解决慢”分开考核；物流侧按 48 小时门槛重算赔付，避免 49—72 小时的工单继续按 v1 漏赔；质量侧对 12 月质量类做批次/品类下钻，但在拿到更多月份前不要宣布“质量恶化”；助手侧先上线版本提示与拒答边界，再谈扩展知识。")
    heading("6.3 限制", 2)
    para("本报告的限制必须写清楚：数据为课程模拟数据，评价文本只有 15 种模板，30 条人工基准是按文本类型分层，不是总体随机样本；12 月只有一个月的增量，不能做趋势外推；工单没有“直播带货”渠道，无法计算该渠道超时率；CSAT 缺失 30.39%，不能用满意度替代归因；助手是离线单文件，不接真实系统，也不做线上部署。")

    # 附录
    page_break()
    heading("附录 A  30 条人工基准与对账", 1)
    para("下表保留 30 条逐条结果，完整字段见 `02_分析/人工标注/差评人工标注_30条.csv` 与 `06_过程/对账表/对账表_30条.csv`。差异只有两条，均保留人工判断。", 8.8)
    rows = []
    for _, r in labels.iterrows():
        rows.append([r.review_id, str(r.star), str(r.text)[:18] if pd.notna(r.text) else "（空）",
                     r.primary_label, r.assistant_label, r.match])
    table(["ID", "星", "原文（节选）", "人工", "规则", "对账"], rows, [1.9, 1.0, 6.8, 3.2, 3.2, 2.2], fs=6.9, keep_together=False)
    caption("表 A-1  30 条人工基准逐条对账")

    page_break()
    heading("附录 B  复现与代码", 1)
    para("所有数字都从 `01_数据/原始数据/` 重跑，不手工改中间表。复现顺序：清洗 → 人工基准 → 归因/SLA → 知识库 → 评测 → 图表 → 报告。完整命令见 README.md。", 8.8)
    table(["步骤", "脚本", "主要输出"], [
        ["清洗与质量标记", "01_数据/清洗脚本/01_build_datasets.py", "tickets_clean.csv、reviews_clean.csv、quality_summary.json"],
        ["人工基准与对账", "02_分析/计算脚本/02_build_labels.py", "差评人工标注_30条.csv、对账表_30条.csv"],
        ["归因与 SLA", "02_分析/计算脚本/03_build_kb.py、04_analyze_patterns.py", "归因对比.csv、SLA分类型.csv、洞察与证伪.csv"],
        ["知识库与助手", "02_分析/计算脚本/07_build_agent.py", "知识库.json、engine.js、客服助手.html"],
        ["评测", "02_分析/计算脚本/06_run_eval.js", "eval_design.json、eval_stress_first.json、eval_blind.json"],
        ["图表与报告", "02_分析/计算脚本/08_make_charts.py、10_build_report.py", "图1—图6、分析报告.docx/pdf"],
    ], [2.5, 7.2, 6.2], fs=7.6)
    caption("表 B-1  复现入口")
    figure("代码节选_清洗.png", "图 B-1  清洗脚本：工单去重与 SLA 双口径", 15.2)
    figure("代码节选_引擎.png", "图 B-2  助手引擎：拒答、定版、检索与引用", 15.2)

    page_break()
    heading("附录 C  过程材料清单", 1)
    table(["材料", "位置", "用途"], [
        ["30 条人工基准", "02_分析/人工标注/差评人工标注_30条.csv", "逐条标签、证据、人工复核"],
        ["对账表", "06_过程/对账表/对账表_30条.csv、对账表_汇总.csv", "人工/规则/报告三方对齐"],
        ["口径卡", "02_分析/中间结果/口径卡.csv", "8 张规则的备选、选择与影响"],
        ["版本裁定卡", "02_分析/中间结果/政策版本裁定卡.csv", "4 张真实工单的版本判断"],
        ["决策日志", "06_过程/决策日志.md", "8 条关键取舍"],
        ["变更响应", "06_过程/变更响应.md", "v2.1、12 月增量、直播渠道"],
        ["AI 使用与纠错", "AI使用记录.md、06_过程/AI纠错记录.md", "提示词、采纳/修改/拒绝、4 个纠错"],
        ["评测集", "02_分析/中间结果/questions_design.json、questions_stress.json、questions_blind.json", "28+10+8 题及判分点"],
        ["复现索引", "06_过程/核心数字复现索引.csv", "报告数字到脚本/中间结果的映射"],
    ], [3.2, 7.8, 4.6], fs=7.6)
    caption("表 C-1  06_过程 与核心交付材料")
    para("以上材料与报告同时提交；缺少任一关键过程材料，报告中的数字就无法复核。", 8.8)


# ---------------- 页眉页脚 ----------------
def header_footer():
    sec = doc.sections[-1]
    sec.different_first_page_header_footer = True
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    font(hp.add_run("大连财经学院 · 202471020 冉啟璇 · 题目 H"), BODY_FONT, 8.2, False, MUTED)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    font(run, BODY_FONT, 8.5, False, MUTED)


# ---------------- 主流程 ----------------
doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(1.9)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)

# 默认样式
style = doc.styles["Normal"]
style.font.name = LATIN
style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

cover()
# 目录单独一节，首页不显示页眉页脚
doc.add_section(WD_SECTION.NEW_PAGE)
sec2 = doc.sections[1]
sec2.page_width = Cm(21.0); sec2.page_height = Cm(29.7)
sec2.top_margin = Cm(2.0); sec2.bottom_margin = Cm(1.9)
sec2.left_margin = Cm(2.2); sec2.right_margin = Cm(2.2)
toc()
body()
header_footer()

out = REPORT / "202471020-冉啟璇-题目H-分析报告.docx"
doc.save(out)
print("saved", out, "paragraphs", len(doc.paragraphs), "tables", len(doc.tables))
