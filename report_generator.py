"""PDF报告生成器 — 一键生成GB 9706.1检测报告"""

import os
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, green, red, grey, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, HRFlowable, KeepTogether,
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from data_model import TestReport, TestRecord, Result

# 注册中文字体
_FONT_REGISTERED = False


def _register_fonts():
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return
    font_paths = [
        ("SimSun", "C:/Windows/Fonts/simsun.ttc"),
        ("SimHei", "C:/Windows/Fonts/simhei.ttf"),
        ("SimKai", "C:/Windows/Fonts/simkai.ttf"),
    ]
    for name, path in font_paths:
        try:
            pdfmetrics.registerFont(TTFont(name, path))
        except Exception:
            pass
    _FONT_REGISTERED = True


FONT_BODY = "SimSun"
FONT_BOLD = "SimHei"

GREEN = HexColor("#27ae60")
RED = HexColor("#e74c3c")
DARK = HexColor("#2c3e50")
LIGHT_BG = HexColor("#f8f9fa")


def _c(text: str, font: str = FONT_BODY, size: int = 10, bold: bool = False,
       align: int = TA_LEFT, color: HexColor = DARK, leading: int = 16) -> Paragraph:
    """创建中文段落"""
    f = FONT_BOLD if bold else font
    style = ParagraphStyle(
        f"ts_{hash(text) % 100000}", fontName=f, fontSize=size,
        leading=leading, alignment=align, textColor=color,
        spaceBefore=2, spaceAfter=2,
    )
    return Paragraph(text, style)


def _hr() -> HRFlowable:
    return HRFlowable(width="100%", thickness=0.5, color=grey, spaceBefore=6, spaceAfter=6)


def _result_badge(result: Result) -> Paragraph:
    if result == Result.PASS:
        return _c("✓ 合格", FONT_BOLD, 10, bold=True, color=GREEN, align=TA_CENTER)
    elif result == Result.FAIL:
        return _c("✗ 不合格", FONT_BOLD, 10, bold=True, color=RED, align=TA_CENTER)
    return _c("— N/A", FONT_BODY, 10, color=grey, align=TA_CENTER)


def build_report(report: TestReport, output_path: str = "output/detection_report.pdf"):
    """构建PDF检测报告"""
    _register_fonts()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title=report.title, author=report.lab_name,
    )

    story = []
    story.extend(_build_header(report))
    story.append(Spacer(1, 8 * mm))
    story.extend(_build_summary_table(report))
    story.append(Spacer(1, 6 * mm))
    story.extend(_build_detail_table(report))

    # 图表
    chart_dir = "output"
    chart_files = ["pass_rate.png", "result_pie.png", "box_plot.png"]
    charts = []
    for cf in chart_files:
        path = os.path.join(chart_dir, cf)
        if os.path.exists(path):
            img = Image(path, width=150 * mm, height=70 * mm)
            charts.append(img)
    if charts:
        story.append(PageBreak())
        story.append(_c("附录：检测数据可视化", FONT_BOLD, 13, bold=True, align=TA_CENTER))
        story.append(Spacer(1, 5 * mm))
        for img in charts:
            story.append(img)
            story.append(Spacer(1, 4 * mm))

    # 结论
    story.append(Spacer(1, 6 * mm))
    story.append(_hr())
    story.extend(_build_conclusion(report))

    doc.build(story)
    return output_path


def _build_header(report: TestReport) -> list:
    return [
        _c(report.title, FONT_BOLD, 18, bold=True, align=TA_CENTER, leading=24),
        Spacer(1, 2 * mm),
        _c(f"依据标准: {report.standard}", FONT_BODY, 9, align=TA_CENTER, color=grey),
        _c(f"检测日期: {report.report_date.strftime('%Y年%m月%d日')}　　检测机构: {report.lab_name or '—'}",
           FONT_BODY, 9, align=TA_CENTER, color=grey),
        _hr(),
    ]


def _build_summary_table(report: TestReport) -> list:
    total = report.total_count
    pass_n = report.pass_count
    fail_n = report.fail_count
    rate = f"{report.pass_rate:.1f}%"
    overall = "合格 ✓" if report.overall_result == Result.PASS else "不合格 ✗"

    data = [
        ["检测项总数", "合格项", "不合格项", "合格率", "综合判定"],
        [str(total), str(pass_n), str(fail_n), rate, overall],
    ]
    table = Table(data, colWidths=[70, 70, 70, 70, 85])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, 1), FONT_BODY),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, grey),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BG),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return [Spacer(1, 3 * mm), _c("一、检测结果汇总", FONT_BOLD, 12, bold=True), Spacer(1, 2 * mm), table]


def _build_detail_table(report: TestReport) -> list:
    headers = ["序号", "样本编号", "测试项目", "实测值", "限值要求", "判定结果", "标准条款"]
    col_widths = [30, 60, 85, 65, 90, 55, 65]

    data = [headers]
    for i, r in enumerate(report.records, 1):
        measured = f"{r.measured_value} {r.unit}"
        if r.limit_value:
            limit_str = f"{r.operator_sign} {r.limit_value} {r.unit}"
        else:
            limit_str = "—"
        result_badge = r.result.value if r.result else "N/A"
        data.append([
            str(i), r.sample_id, r.test_item, measured,
            limit_str, result_badge, r.clause or "—",
        ])

    table = Table(data, colWidths=col_widths)
    row_count = len(data)

    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), FONT_BODY),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.4, grey),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]

    # FAIL行标红
    for row_idx in range(1, row_count):
        if data[row_idx][5] == "FAIL":
            style_cmds.append(("BACKGROUND", (0, row_idx), (-1, row_idx), HexColor("#ffeaea")))
            style_cmds.append(("TEXTCOLOR", (0, row_idx), (-1, row_idx), RED))
            style_cmds.append(("FONTNAME", (0, row_idx), (-1, row_idx), FONT_BOLD))

    # 斑马纹
    for row_idx in range(1, row_count):
        if data[row_idx][5] != "FAIL" and row_idx % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, row_idx), (-1, row_idx), LIGHT_BG))

    table.setStyle(TableStyle(style_cmds))

    return [
        Spacer(1, 4 * mm),
        _c("二、检测数据明细", FONT_BOLD, 12, bold=True),
        Spacer(1, 2 * mm),
        table,
    ]


def _build_conclusion(report: TestReport) -> list:
    overall = report.overall_result
    if overall == Result.PASS:
        conclusion = "经检测，该设备所有测试项目均符合 GB 9706.1-2020 标准相关条款要求，判定为合格。"
        color = GREEN
    else:
        conclusion = "经检测，该设备部分测试项目不符合 GB 9706.1-2020 标准限值要求，判定为不合格。详见不合格项明细。"
        color = RED

    fail_items = [r for r in report.records if r.result == Result.FAIL]
    lines = [
        Spacer(1, 3 * mm),
        _c("三、检测结论", FONT_BOLD, 12, bold=True),
        Spacer(1, 2 * mm),
        _c(conclusion, FONT_BOLD, 11, bold=True, color=color, leading=20),
    ]
    if fail_items:
        lines.append(Spacer(1, 3 * mm))
        lines.append(_c("不合格项:", FONT_BOLD, 10, bold=True, color=RED))
        for r in fail_items:
            lines.append(_c(f"  · {r.test_item}: 实测 {r.measured_value} {r.unit}, "
                            f"限值 {r.operator_sign} {r.limit_value} {r.unit} [{r.clause}]",
                            FONT_BODY, 9, color=RED))
    return lines
