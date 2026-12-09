# 202471020 冉啟璇
"""按学院给定的五段式目录生成《实训报告》DOCX。"""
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

INK = RGBColor(0, 0, 0)
MUTED = RGBColor(85, 85, 85)
GREEN = RGBColor(31, 92, 76)
HEAD_FONT = "黑体"
BODY_FONT = "宋体"
LATIN = "Times New Roman"
BODY_SIZE = 12.0       # 小四
H1_SIZE = 14.0         # 四号
H2_SIZE = 12.0
TITLE_SIZE = 22.0      # 二号
NAVY_FILL = "1f4f43"
LIGHT_FILL = "eef5f0"

LAST_TABLE = None
TITLE = "题目 H：电商客服智能体与差评归因助手"
STUDENT = "冉啟璇"
SID = "202471020"
CLASS_NAME = "24级电商（商务智能方向）班"
TEACHER = "孙智广"

quality = json.loads((MID / "quality_summary.json").read_text(encoding="utf-8"))
tickets = json.loads((MID / "tickets_summary.json").read_text(encoding="utf-8"))
manual = json.loads((MID / "manual_label_summary.json").read_text(encoding="utf-8"))
ev = json.loads((MID / "eval_summary.json").read_text(encoding="utf-8"))
kb = json.loads((MID / "kb_summary.json").read_text(encoding="utf-8"))
diffs = pd.read_csv(MID / "政策差异表.csv", encoding="utf-8-sig")
cards = pd.read_csv(MID / "政策版本裁定卡.csv", encoding="utf-8-sig")
labels = pd.read_csv(ROOT / "02_分析/人工标注/差评人工标注_30条.csv", encoding="utf-8-sig")
stability = pd.read_csv(MID / "结论稳定性表.csv", encoding="utf-8-sig")


def font(run, name=BODY_FONT, size=BODY_SIZE, bold=False, color=INK):
    run.font.name = LATIN
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)


def para(text="", size=BODY_SIZE, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=3, line=1.28, indent=True, name=BODY_FONT):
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
    p.paragraph_format.space_before = Pt(8 if level == 1 else 5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.12
    r = p.add_run(text)
    font(r, HEAD_FONT, H1_SIZE if level == 1 else H2_SIZE, True, INK)
    return p


def caption(text):
    global LAST_TABLE
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    font(r, BODY_FONT, 9.0, False, MUTED)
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
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def row_no_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def table(headers, rows, widths, fs=8.2, header_fill=NAVY_FILL, keep_together=True):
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
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    for ri, row in enumerate(rows, start=1):
        row_no_split(t.rows[ri])
        t.rows[ri].height = Cm(0.38)
        t.rows[ri].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.width = Cm(widths[ci])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 and len(headers) > 2 else WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            c.paragraphs[0].paragraph_format.line_spacing = 1.02
            r = c.paragraphs[0].add_run(str(val))
            font(r, BODY_FONT, fs, False)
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
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def figure(name, text, width=15.0):
    global LAST_TABLE
    LAST_TABLE = None
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(FIG / name), width=Cm(width))
    caption(text)


def page_break():
    doc.add_page_break()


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
    font(p.add_run("大作业名称：" + TITLE), HEAD_FONT, 15.2, True)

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


def toc():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(14)
    font(p.add_run("目  录"), HEAD_FONT, 18, True)
    entries = [
        ("一、总体介绍", "3"),
        ("二、数据分析", "4"),
        ("三、数据可视化", "8"),
        ("四、运行结果及总结分析", "9"),
        ("五、感想及体会", "11"),
        ("附录 A  30 条人工基准与对账", "12"),
        ("附录 B  复现与代码", "13"),
        ("附录 C  过程材料清单", "15"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        font(p.add_run(title), BODY_FONT, 12)
        p.add_run("\t")
        font(p.add_run(page), BODY_FONT, 12)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    font(p.add_run("说明：页码为全文连续页码；封面与目录不计入正文页数。"), BODY_FONT, 9.0, False, MUTED)
    doc.add_page_break()


def body():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    font(p.add_run(TITLE), HEAD_FONT, TITLE_SIZE, True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    font(p.add_run(f"{STUDENT}｜{SID}｜{CLASS_NAME}｜指导教师：{TEACHER}"), BODY_FONT, 10.0, False, MUTED)

    para("云集市的售后政策在 2026 年 4 月和 12 月连续调整，客服仍用旧口径回答，投诉因此增加。本报告按“先看数据、再定口径、最后做助手”的顺序，完成差评归因、版本知识库、离线客服助手与评测。")

    heading("一、总体介绍", 1)
    heading("（一）本次项目背景及目的", 2)
    para("云集市是一家综合电商平台，客服中心约 30 个坐席，在线客服、电话、邮件、社交媒体四个渠道并行。2026 年 4 月，售后政策从 v1 切到 v2：无理由退货由 7 天延长到 15 天，换货由 15 天延长到 30 天，首次响应由 12 小时缩短到 4 小时，物流赔付门槛由 72 小时降到 48 小时，赔付比例由 5% 提高到 8%；12 月又追加 v2.1，把金卡会员的非质量退货运费从“商家全额”改为“单笔不超过 20 元”。条款变了，客服话术没有同步，同一笔退货在 3 月、5 月、12 月可能得到三个答案。")
    para("项目的目的不是做一个“会聊天的窗口”，而是回答三个业务问题：差评到底在骂什么；某一条工单应按哪一版政策回答；助手在什么情况下必须拒答。对应三步任务：第一步人工标注 30 条差评、写 6 张归因口径卡、做版本差异表与 4 张真实工单裁定卡；第二步把三版政策与商品 FAQ 整理成结构化知识条目，做可运行的离线助手和不少于 20 题的评测集；第三步响应 v2.1、12 月增量和“直播带货”渠道变更，输出结论稳定性表。项目不接真实客服系统，不做线上部署，不记录或推断可识别个人信息。")
    heading("（二）数据介绍", 2)
    para("数据来自课程材料包 `01_题目素材包/题目H_电商客服智能体与差评归因助手/`，并复制到项目的 `01_数据/原始数据/`。工单表 `tickets.csv` 2,734 行，含 3 个重复工单 ID；评价主表 `reviews.csv` 3,590 行，含反讽与约 8% 空文本；12 月增量 `reviews_ext.csv` 500 行。文档包括《售后政策 v1》（2025-06-01 至 2026-03-31）、《售后政策 v2》（2026-04-01 至 2026-11-30）、《售后政策 v2.1》（2026-12-01 起）和《商品 FAQ》。主要字段有 ticket_id、create_date、channel、issue_type、first_response_h、resolve_h、sla_hours、star、text、customer_id。")
    table(["材料", "规模", "主要字段 / 内容", "本报告用途"], [
        ["tickets.csv", "2,734 行（3 个 ID 重复）", "ticket_id、create_date、channel、issue_type、first_response_h、resolve_h、sla_hours、csat", "去重、SLA 双口径、版本裁定"],
        ["reviews.csv", "3,590 行", "review_id、date、star、text、customer_id", "差评归因、反讽 / 空文本 / 刷单"],
        ["reviews_ext.csv", "500 行", "同主表，日期为 2026-12", "变更响应、稳定性比较"],
        ["政策 v1/v2/v2.1", "3 份文档", "退货、换货、首响、物流、运费", "知识库与版本判定"],
        ["商品 FAQ", "6 组", "退货、换货、会员、优惠券、物流、保修", "非政策类问答"],
    ], [3.2, 2.7, 7.1, 4.0], fs=8.0)
    caption("表 1  原始材料、规模与用途")
    para("工单覆盖 2025-06-01 至 2026-11-30，评价主表覆盖 2025-06 至 2026-11，12 月增量覆盖 2026-12；三份政策的生效区间首尾衔接。所有日期按 ISO 格式解析为可比较的日期，版本判定只按“工单/评价发生日期”落区间，不按文件修改时间或报告写作时间。")
    heading("（三）技术说明", 2)
    para("课程给出的参考平台是 WorkBuddy（智能体编排、RAG 知识库、单文件应用生成），对应第 8 课智能体端到端与权限、第 9 课知识库 RAG 与工作流、第 10 课低代码问答智能体、第 11 课多智能体与 AgentOps、第 13 课 AI IDE。本项目采用它的方法框架，实际交付用 Python 3.12 + pandas + matplotlib + python-docx 做数据与报告，用原生 HTML/JavaScript 做单文件离线助手，原因是离线可复现、不需要账号和网络。所有 AI 生成代码都记录在 `AI使用记录.md` 与 `06_过程/AI纠错记录.md`，没有把“模型说的”直接当事实。")

    heading("二、数据分析", 1)
    heading("（一）数据观察", 2)
    heading("1. 准备数据分析环境", 3)
    para("环境为 Python 3.12，依赖 pandas、numpy、matplotlib、Pillow、python-docx。读取统一用 `pd.read_csv(..., encoding='utf-8-sig')`，项目根用 `Path(__file__).resolve().parents[2]` 定位，避免把本机绝对路径写进脚本；原始文件 MD5 与字节数记在 `01_数据/源文件校验.csv`。清洗脚本 `01_数据/清洗脚本/01_build_datasets.py` 一次输出 `tickets_clean.csv`、`reviews_clean.csv`、`reviews_ext_clean.csv`、`tickets_duplicates.csv`。重跑后行数固定为 2,731 / 3,590 / 500，日期列可直接比较；这一步的验收标准是“重跑一致、行数与数据说明一致”。")
    figure("图1_分析路线.png", "图 1  从数据体检、定版、归因到评测的五步路线；所有结论可回到原始行。", 15.0)
    heading("2. 读入工单、评价与两版政策", 3)
    para("读入后先确认日期范围：工单 2025-06-01 至 2026-11-30，评价主表 2025-06 至 2026-11，12 月增量 2026-12；v1 为 2025-06-01 至 2026-03-31，v2 为 2026-04-01 至 2026-11-30，v2.1 从 2026-12-01 起。三版政策不是“三个文件名”，而是三段互斥的生效区间；任取一条工单，先看发生日期落在哪个区间，再取对应条款。")
    table(["版本", "生效区间", "关键变化", "状态"], [
        ["v1", "2025-06-01—2026-03-31", "退货 7 天、换货 15 天、首响 12h、物流 72h 赔 5%", "历史"],
        ["v2", "2026-04-01—2026-11-30", "退货 15 天、换货 30 天、首响 4h、物流 48h 赔 8%、金卡运费全免", "历史"],
        ["v2.1", "2026-12-01 起", "金卡运费改为单笔≤20 元；银卡及以下客户承担；其余同 v2", "现行"],
    ], [1.6, 5.0, 8.8, 1.6], fs=8.0)
    caption("表 2  三版售后政策的生效区间与关键变化")
    para("举三个真实工单：T01410 发生在 2026-03-08，首响 9.0 小时，按 v1 的 12 小时上限“不超时”，若误用 v2 会被判超时；T01679 发生在 2026-05-01，首响 11.7 小时，按 v2 的 4 小时上限“超时”，若误用 v1 会漏判；T01682 发生在 2026-05-02，物流 65.6 小时，按 v2 的 48 小时门槛应赔 8%，若误用 v1 会漏赔。4 张裁定卡见 2.3 表 5。")
    figure("图2_政策版本时间轴.png", "图 2  三版政策的生效窗口与关键条款；历史版本必须带生效区间，不能冒充现行。", 15.2)
    heading("3. 检查数据", 3)
    heading("3.1 统计重复工单与空文本评价", 3)
    para("重复工单为 T00001、T00002、T00003 三个 ID，各出现两次，共 6 行；逐字段比对后保留首条、删除 3 行，工单从 2,734 降到 2,731。去重前首响超时 365/2,734=13.35%、解决超时 1,954/2,734=71.47%；去重后分别为 365/2,731=13.37%、1,952/2,731=71.48%，变化不到 0.02 个百分点，说明重复行不会改变 SLA 结论，但分母必须说清楚。重复行单独保存在 `tickets_duplicates.csv`。")
    para("空文本评价 287 条，占 7.99%，其中差评 118 条、非差评 169 条。空文本不等于差评，也不能按星级替客户“猜”一个原因；本项目把它单列为“证据不足”，仍留在差评分母中。做敏感性检查：剔除空文本后，服务响应 26.85%、履约 25.45%、质量 20.92%，排序仍是服务第一、履约第二、质量第三，说明“空文本单列”没有改变主结论，但会改变各类的百分比。另有 CSAT 缺失 830 条（30.39%），只作辅助，不用它替代差评归因。")
    heading("3.2 识别疑似刷单", 3)
    para("刷单规则为“同一 customer_id、48 小时时间窗内、≥3 条五星”，参数写在清洗脚本中，可调整并重跑。主表命中 8 条，均为 C0099 在 2026-08-12 连续 8 条五星，文本都是“很好很好”，占五星 1,069 条的 0.75%；12 月增量命中 12 条，涉及 C0174、C0217、C0481、C0390 四位客户，各 3 条，占增量五星 168 条的 7.14%。完整记录用 `fake_flag=是` 标记，保留在 `reviews_clean.csv` 与 `reviews_ext_clean.csv`，不删除、不悄悄从满意度里剔除。")
    para("刷单对均值的影响另做敏感性：主表星级均值 3.0786，剔除强证据后 3.0743，差 0.0043；12 月 3.2900→3.2480，差 0.0420。差异很小，所以“刷单显著拉高均值”的假设不成立；但 8 条和 12 条强证据仍需单独标记，不能把刷单当真实满意度。")
    heading("（二）数据清洗", 2)
    heading("1. 重复工单处理", 3)
    para("按 ticket_id 去重，保留首条，删除 3 条重复行；重复行的渠道、问题类型、首响、解决、SLA、CSAT 与首条一致，删除不改变单条工单的事实。去重记录包含删除条数、原行号与字段比对结果，输出到 `tickets_duplicates.csv` 和 `06_过程/决策日志.md`；去重前后超时率如上，均可由 `01_build_datasets.py` 复算。")
    heading("2. 空文本与非文本评价处理", 3)
    para("空文本单列 `text_blank=True`，归因时统一进“证据不足”，不按星级外推；图片评价只取星级与文本，不把图片内容当成已识别的事实。含空文本时证据不足占差评 8.05%；不含空文本时该口径消失，其余五类分母变为 1,348，服务 26.85%、履约 25.45%、质量 20.92%、描述 14.76%、退换 12.02%，排序不变。报告同时给出两种口径，避免只用一种分母讲“第一大原因”。")
    heading("3. 反讽与刷单标记", 3)
    para("反讽规则为“正向评价词与负向结果同句共现”，且只在 1—3 星判定；主表命中 624 条，其中 1—2 星 505 条，占差评 34.45%。每条反讽都在 `差评人工标注_30条.csv` 里保留 evidence，例如“真是太好了，等了三个月才收到”：字面是“太好了”，结果是“等三个月”，因此归履约而不是服务表扬。刷单标记见 3.2，不进入满意度均值。")
    para(f"30 条人工基准按文本类型分层：空文本 5 条、反讽 9 条、直述 16 条；人工主归因分布为履约 9、描述 6、证据不足 5、服务 4、质量 4、退换 2。规则与人工逐条对账 28/30，一致率 {manual['accuracy']:.2f}%，误差 6.67%，低于 10% 的要求。两条差异是 V02201、V02248：人工判“描述偏差”，规则先命中“换货麻烦”判“退换流程”；报告保留人工判断，不为了 100% 反向改标签。")
    table(["类型", "条数", "人工主归因分布", "对账用途"], [
        ["空文本", "5", "证据不足 5", "验证不按星级外推"],
        ["反讽", "9", "履约 5、服务 1、质量 3", "验证正向词 + 负向结果"],
        ["直述", "16", "服务 3、履约 4、质量 1、描述 6、退换 2", "验证主因优先与边界"],
        ["合计", "30", "服务 4、履约 9、质量 4、描述 6、退换 2、证据 5", "28/30 一致，误差 6.67%"],
    ], [2.2, 1.8, 8.7, 4.5], fs=8.2)
    caption("表 3  30 条人工基准的构成（2026-05，n=30）")
    heading("（三）数据分析", 2)
    heading("1. 结构化知识条目与版本裁定", 3)
    para(f"知识库共 {kb['entries']} 条：v1 7 条、v2 9 条、v2.1 10 条、FAQ 6 条；按状态分为历史 16 条、现行 10 条、长期有效 6 条。每条包含来源文档、条款号、原文、生效区间、版本状态与拒答边界；`知识条目表.csv` 是可检索表，`知识库.json` 是助手读取的底库。政策差异共 9 处，表 4 列 7 处核心差异，另两处是银卡及以下运费、v2.1 与 v2 的衔接条款。")
    table(["条款", "v1", "v2", "v2.1", "影响"], [
        ["无理由退货", "7 天", "15 天", "15 天", "3 月工单不能按 15 天承诺"],
        ["换货期限", "15 天", "30 天", "30 天", "4 月后窗口变宽"],
        ["首次响应", "12 小时", "4 小时", "4 小时", "4.6—12 小时在 v1 不超时、v2 超时"],
        ["服务态度解决", "未单列", "4 小时", "4 小时", "服务态度类单独考核"],
        ["物流赔付门槛", "72 小时", "48 小时", "48 小时", "49—72 小时从“不赔”变“应赔”"],
        ["物流赔付比例", "5%", "8%", "8%", "同一延误赔付金额上升"],
        ["金卡非质量运费", "客户承担", "商家全额", "商家承担、单笔≤20 元", "12 月不能沿用 v2 的“全免”"],
    ], [3.2, 2.4, 2.4, 4.2, 4.5], fs=7.8)
    caption("表 4  7 处核心政策差异（完整 9 处见 `政策差异表.csv`）")
    table(["工单", "日期", "事实", "适用版本", "裁定"], [
        [r.ticket_id, r.发生日期, r.问题, r.适用版本, r.裁定] for _, r in cards.iterrows()
    ], [2.0, 2.7, 5.5, 2.2, 4.2], fs=7.8)
    caption("表 5  4 张真实工单的版本裁定卡")
    heading("2. 问答助手、评测集与对账", 3)
    para("助手按固定顺序执行：先判断是否涉及个人信息或未公开财务数据，是则拒答；再从问题中抽取日期/版本，按发生日期定版；然后识别意图（退货、换货、运费、物流、SLA、FAQ），检索知识条目；最后按【结论】【依据】【版本】【提示】四段输出，依据必须引用原文和条款号。这个顺序保证隐私问题不进入检索，历史问题不会被最新版覆盖。")
    para("示例：问“2026 年 12 月金卡退货运费谁承担？”答“【结论】v2.1 期间金卡及以上会员的非质量问题退货运费由商家承担，单笔不超过 20 元；【依据】售后政策_v2.1_2026-12.docx 二、运费承担；【版本】v2.1（2026-12-01 起，现行）；【提示】v2 期间是全额，不能倒推。”问“客户手机号是多少？”助手直接拒答，不查、不猜。")
    para("评测分三层：设计集 28 题（正常、版本、冲突、拒答各 7 题），压力集 10 题（口语化、省略主语、带/不带日期），盲测 8 题（只跑最终版，不调参）。结果：设计集 28/28，压力集首跑 6/10（strict 模式只认书面词），补口语同义词后 10/10，盲测 8/8；设计集拒答 7/7、盲测拒答 1/1，合计应拒答 8/8。设计集与知识库同源，100% 是上限值，不代表开放问法泛化；首跑失败题 S01、S04、S09、S10 及原始结果都保留。")

    heading("三、数据可视化", 1)
    heading("（一）配置可视化环境", 2)
    para("可视化使用 matplotlib 3.11（脚本要求 ≥3.8），中文字体为 Noto Sans CJK SC，设置 `axes.unicode_minus=False` 防止负号方块；图以 PNG 输出，dpi=220，宽度均超过 1,200 px。数据来源固定为 `02_分析/人工标注/差评人工标注_30条.csv`、`02_分析/中间结果/eval_design.json`、`eval_stress_first.json`、`eval_stress_final.json`、`eval_blind.json`；绘图脚本为 `02_分析/计算脚本/08_make_charts.py`，重跑生成同名文件。")
    heading("（二）绘图设置", 2)
    table(["要求", "本报告落实", "要求", "本报告落实"], [
        ["1 图表内容", "至少 2 张：图3 差评真实归因分布、图4 评测集按题型通过率", "8 配色与可读性", "统一深绿/浅绿/沙色，避免红绿对比，关键数值加粗"],
        ["2 口径一致", "归因图分母为人工样本 n=30；图注写 2026-05", "9 文件命名", "图N_图名.png，与报告图号一一对应"],
        ["3 坐标轴与单位", "横轴“评价条数（条）”、纵轴“人工主归因”；评测图纵轴“通过率（%）”", "10 可复现", "08_make_charts.py 固定数据源与参数，重跑一致"],
        ["4 标题与口径", "每图有标题；标题/图注写明样本量与时间范围", "11 图注", "每图 1—2 句，说明支持哪条结论"],
        ["5 数据一致性", "图值可由 CSV/JSON 回算；正文数字与图一致", "12 局限", "图注注明 n=30、设计集同源上限、单月增量"],
        ["6 中文与符号", "Noto Sans CJK；负号与百分号正常显示", "13 实现不限", "matplotlib 绘制，未复制他人成品图"],
        ["7 图形规格", "PNG，dpi=220，宽度≥1,200 px", "", ""],
    ], [3.4, 8.0, 3.4, 4.4], fs=7.8)
    caption("表 6  13 条绘图设置与落实情况")
    figure("图3_差评真实归因分布.png", "图 3  差评真实归因分布（人工基准 n=30，2026-05）。分母为人工标注样本数，空文本 5 条全部归“证据不足”；样本按文本类型分层，不是总体随机样本。", 14.6)
    figure("图4_评测题型通过率.png", "图 4  评测集按题型通过率。设计集四类各 7 题，压力集首跑 strict 6/10、修正后 10/10，盲测 8/8；设计集与知识库同源，100% 只作上限值。", 15.2)

    heading("四、运行结果及总结分析", 1)
    para("运行结果可以概括为“一套助手、一张归因表、一套评测集”。助手 `03_应用/客服助手.html` 为单文件，双击即可离线运行，不联网、不调用外部模型；回答固定包含【结论】【依据】【版本】【提示】，每条依据带文档名和条款号；涉及个人信息、未公开财务或材料未约定问题时拒答。差评归因表把 1,466 条差评按主因归入六类，服务 362 条（24.69%）、履约 343 条（23.40%）、质量 282 条（19.24%）、描述 199 条（13.57%）、退换 162 条（11.05%）、证据不足 118 条（8.05%）；服务+履约 705 条，占 48.09%。")
    figure("图5_助手界面.png", "图 5  单文件离线客服助手：回答带【结论】【依据】【版本】【提示】，并显示引用原文。", 14.8)
    para("评测结果：人工 30 条与规则对账 28/30，误差 6.67%；设计集 28/28、压力集首跑 6/10、修正后 10/10、盲测 8/8；应拒答 8/8 全部拒答。版本裁定用 4 张真实工单验证：T01410、T01408 在 v1 下分别“不超时”“不赔付”，T01679、T01682 在 v2 下分别“超时”“赔 8%”，同一事实换版本会得到相反结论。")
    table(["洞察", "主表", "12 月", "判定"], [
        [r["洞察"], r["主表"], r["12月"], r["判定"]] for _, r in stability.iterrows()
    ], [4.3, 3.7, 3.3, 4.3], fs=8.0)
    caption("表 7  结论稳定性：服务类减弱、质量类加强、空文本与刷单判断稳定")
    para("三条假设中，H1“服务响应是差评第一因”被支持（24.69% > 19.24%，差 5.45 个百分点）；H2“质量与破损是第一因”被推翻（质量排第三）；H3“刷单强证据显著拉高星级均值”被推翻（3.0786→3.0743，差 0.0043）。被推翻的假设没有删掉，和 5 条洞察、证伪条件一起留在 `洞察与证伪.csv` 与 `06_过程/答辩记录/模拟答辩.md`。")
    para("建议分三层：近期先抓服务响应，把服务态度类的首响从 4 小时压到可监控的分段目标，把“没人理”和“解决慢”分开考核；物流侧按 48 小时门槛重算赔付，避免 49—72 小时继续按 v1 漏赔；质量侧对 12 月质量类做批次/品类下钻，但只有一个月增量，不能宣布“质量恶化”。助手侧先上线版本提示与拒答边界，再扩展知识，不能为了覆盖率放弃定版。")
    para("限制也必须写清楚：数据为课程模拟数据，评价文本约 15 种模板；30 条人工基准按文本类型分层，不是总体随机样本；12 月只有一个月的增量，不能做趋势外推；工单没有“直播带货”渠道，无法计算该渠道超时率；CSAT 缺失 30.39%，不能用满意度替代归因；助手是离线单文件，不接真实系统，也不做线上部署。")

    heading("五、感想及体会", 1)
    para("这次作业让我意识到，数据分析最难的不是把代码跑通，而是先把口径说清楚。重复工单、空文本、反讽和刷单，每一个都足以让“差评率”变味；如果不把处理规则提前写下来，最后很容易看到什么结果就改什么口径。人工标注 30 条也让我明白，规则不是万能的：V02201 和 V02248 两条，人工看到“尺码偏小”，规则先看到“换货麻烦”，两种判断都合理，报告应该保留差异而不是硬改成 100%。")
    para("第二个体会是“版本”在业务里不是背景信息，而是答案的一部分。同一句“还能退吗”，3 月和 5 月、12 月的答案不同；助手如果只会检索，不会定版，越流畅越危险。第三个体会是拒答边界：以前总觉得助手应该尽量回答，这次才知道，对个人信息、未公开财务和材料没有约定的事，明确说“不知道”比编一个答案更专业。最后，AI 可以帮我写代码、改文字，但数据、口径、引用和结论必须自己核对；过程留痕不是形式，而是让别人能复现、也让自己敢负责。")

    page_break()
    heading("附录 A  30 条人工基准与对账", 1)
    para("下表保留 30 条逐条结果；完整字段见 `02_分析/人工标注/差评人工标注_30条.csv` 与 `06_过程/对账表/对账表_30条.csv`。差异只有 V02201、V02248 两条，均保留人工判断。", 9.5)
    rows = []
    for _, r in labels.iterrows():
        rows.append([
            r.review_id, str(r.star), str(r.text)[:16] if pd.notna(r.text) else "（空）",
            r.primary_label, r.assistant_label, str(r.evidence)[:12], r.match,
        ])
    table(["ID", "星", "原文（节选）", "人工", "规则", "证据（节选）", "对账"], rows,
          [1.6, 0.8, 4.2, 2.2, 2.2, 3.6, 1.4], fs=6.6, keep_together=False)
    caption("表 A-1  30 条人工基准逐条对账（2026-05）")

    page_break()
    heading("附录 B  复现与代码", 1)
    para("所有数字都从 `01_数据/原始数据/` 重跑，不手工改中间表。复现顺序：清洗 → 人工基准 → 归因/SLA → 知识库 → 评测 → 图表 → 报告；完整命令见 README.md。代码截图带“202471020 冉啟璇”标识，核心脚本如下。", 9.5)
    table(["步骤", "脚本", "主要输出"], [
        ["清洗与质量标记", "01_数据/清洗脚本/01_build_datasets.py", "tickets_clean.csv、reviews_clean.csv、quality_summary.json"],
        ["人工基准与对账", "02_分析/计算脚本/02_build_labels.py", "差评人工标注_30条.csv、对账表_30条.csv"],
        ["知识库/归因/SLA", "02_分析/计算脚本/03_build_kb.py、04_analyze_patterns.py", "知识库.json、归因对比.csv、SLA分类型.csv"],
        ["助手/评测", "02_分析/计算脚本/07_build_agent.py、06_run_eval.js", "客服助手.html、eval_design.json、eval_stress_first.json"],
        ["图表与报告", "02_分析/计算脚本/08_make_charts.py、10b_build_practice_report.py", "图1—图4、实训报告.docx/pdf"],
    ], [3.0, 7.0, 6.0], fs=7.6)
    caption("表 B-1  复现入口")
    figure("代码节选_清洗.png", "图 B-1  清洗脚本：工单去重与 SLA 双口径（代码含学号标识）", 14.8)
    figure("代码节选_引擎.png", "图 B-2  助手引擎：拒答、定版、检索与引用（代码含学号标识）", 14.8)
    figure("代码节选_知识库.png", "图 B-3  知识库脚本：9 处政策差异与 4 张版本裁定卡（代码含学号标识）", 14.6)

    page_break()
    heading("附录 C  过程材料清单", 1)
    table(["材料", "位置", "用途"], [
        ["30 条人工基准", "02_分析/人工标注/差评人工标注_30条.csv", "逐条标签、证据、人工复核"],
        ["对账表", "06_过程/对账表/对账表_30条.csv、对账表_汇总.csv", "人工/规则/报告三方对齐"],
        ["口径卡", "02_分析/中间结果/口径卡.csv", "8 张规则的备选、选择与影响"],
        ["版本裁定卡", "02_分析/中间结果/政策版本裁定卡.csv", "4 张真实工单的版本判断"],
        ["变更响应", "06_过程/变更响应.md", "v2.1、12 月增量、直播渠道"],
        ["AI 使用与纠错", "AI使用记录.md、06_过程/AI纠错记录.md", "提示词、采纳/修改/拒绝、5 个纠错"],
        ["复现索引", "06_过程/核心数字复现索引.csv", "报告数字到脚本/中间结果的映射"],
        ["相似度自检", "06_过程/相似度自检/", "与已有项目的报告/代码比对"],
    ], [3.3, 7.7, 4.7], fs=7.8)
    caption("表 C-1  06_过程 与核心交付材料")
    para("以上材料与报告同时提交；缺少任一关键过程材料，报告中的数字就无法复核。", 9.5)


def header_footer():
    sec = doc.sections[-1]
    sec.different_first_page_header_footer = True
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    font(hp.add_run("大连财经学院 · 202471020 冉啟璇 · 题目H"), BODY_FONT, 8.5, False, MUTED)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    font(run, BODY_FONT, 8.5, False, MUTED)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(1.9)
sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
style = doc.styles["Normal"]
style.font.name = LATIN
style.font.size = Pt(BODY_SIZE)
style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

cover()
doc.add_section(WD_SECTION.NEW_PAGE)
sec2 = doc.sections[1]
sec2.page_width = Cm(21.0); sec2.page_height = Cm(29.7)
sec2.top_margin = Cm(2.0); sec2.bottom_margin = Cm(1.9)
sec2.left_margin = Cm(2.2); sec2.right_margin = Cm(2.2)
toc()
body()
header_footer()

out = REPORT / "202471020-冉啟璇-题目H-实训报告.docx"
doc.save(out)
print("saved", out, "paragraphs", len(doc.paragraphs), "tables", len(doc.tables))
