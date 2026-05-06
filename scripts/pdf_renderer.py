from __future__ import annotations

import math
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

import bootstrap  # noqa: F401
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.pdfmetrics import registerFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from annotation_layers import (
    flatten_canonical_errors,
    RenderFragment,
    flatten_annotation_layers,
    fragments_from_correction,
    fragments_from_upgrade,
    render_pdf_markup_from_fragments,
)
from correction_blocks import normalize_corrections
from input_models import CanonicalSentenceError, ErrorCatalogEntry, ReportModel, RequestModel, flatten_sentences
from problem_summary import normalize_chart_slices, normalize_problem_summary
from template_guidance import get_task_type_definition


def append_error_entry_details(story, entry: CanonicalSentenceError, styles) -> None:
    story.append(
        Paragraph(
            f"错误点：{escape(entry.error_type_zh)}；错误词/短语：{escape(entry.error_text)}",
            styles["report_zh_body"],
        )
    )
    story.append(Paragraph(f"老师批注：{escape(entry.teacher_note.summary_zh)}", styles["report_zh_body"]))
    for block in entry.teacher_note.note_blocks:
        story.append(Paragraph(escape(block.content_zh), styles["report_zh_body"]))


def render_pdf_report(request: RequestModel, report: ReportModel, output_path: Path) -> None:
    registerFont(UnicodeCIDFont("STSong-Light"))
    styles = build_styles()
    story = []

    title = request.essay_title or "IELTS 写作批改报告"
    story.append(Paragraph(escape(title), styles["report_title"]))
    if request.prompt_text:
        story.append(Paragraph("作文题目", styles["report_label"]))
        story.append(Paragraph(escape(request.prompt_text), styles["report_zh_body"]))

    meta_bits = []
    if request.student_name:
        meta_bits.append(f"学生：{escape(request.student_name)}")
    meta_bits.append(f"句子数：{len(flatten_sentences(report.essay))}")
    story.append(Paragraph(" | ".join(meta_bits), styles["report_meta"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Initial Scoring / 初始评分", styles["report_heading"]))
    story.append(Paragraph(f"总分：Band {report.initial_score.overall_band:.1f}", styles["report_zh_body"]))
    story.append(Paragraph(f"评分说明：{escape(report.initial_score.explanation_zh)}", styles["report_zh_body"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Original Essay with Markings / 原文批改", styles["report_heading"]))
    canonical_by_sentence = group_canonical_errors_by_sentence(report.canonical_errors)
    for paragraph in report.essay.paragraphs:
        fragments: list[RenderFragment] = []
        for index, sentence in enumerate(paragraph.sentences):
            fragments.extend(flatten_canonical_errors(sentence.text, canonical_by_sentence.get(sentence.sentence_id, [])))
            if index < len(paragraph.sentences) - 1:
                fragments.append(RenderFragment(text=" "))
        story.append(Paragraph(render_pdf_markup_from_fragments(fragments), styles["report_essay"]))
        story.append(Spacer(1, 8))

    story.append(Paragraph("Sentence-by-Sentence Corrections / 逐句批改", styles["report_heading"]))
    sentence_map = {sentence.sentence_id: sentence for sentence in flatten_sentences(report.essay)}
    error_map = canonical_by_sentence
    for correction in normalize_corrections(report.corrections):
        sentence = sentence_map[correction.sentence_id]
        original_markup = render_pdf_markup_from_fragments(
            flatten_canonical_errors(sentence.text, error_map.get(correction.sentence_id, []))
        )
        corrected_markup = build_corrected_sentence_markup(correction)

        story.append(Paragraph(f"第 {correction.sentence_number} 句", styles["report_subheading"]))
        story.append(Paragraph(f"<b>原句：</b>{original_markup}", styles["report_essay"]))
        story.append(Paragraph(f"<b>错误总评：</b>{escape(correction.problems_found_zh)}", styles["report_zh_body"]))

        sentence_errors = error_map.get(correction.sentence_id, [])
        if sentence_errors:
            story.append(Paragraph("<b>具体错误点：</b>", styles["report_zh_body"]))
            for index, entry in enumerate(sentence_errors, start=1):
                story.append(Paragraph(f"{index}.", styles["report_zh_body"]))
                append_error_entry_details(story, entry, styles)

        if correction.show_revision_advice and correction.suggested_revisions_zh:
            story.append(Paragraph("<b>修改建议：</b>", styles["report_zh_body"]))
            for index, suggestion in enumerate(correction.suggested_revisions_zh, start=1):
                story.append(Paragraph(f"{index}. {escape(suggestion)}", styles["report_zh_body"]))

        if correction.reasons_zh:
            story.append(Paragraph("<b>老师补充：</b>", styles["report_zh_body"]))
            for index, reason in enumerate(correction.reasons_zh, start=1):
                story.append(Paragraph(f"{index}. {escape(reason)}", styles["report_zh_body"]))

        story.append(Paragraph(f"<b>修改后句子：</b>{corrected_markup}", styles["report_essay"]))
        if correction.corrected_sentence_note_zh.strip():
            story.append(Paragraph(f"中文说明：{escape(correction.corrected_sentence_note_zh.strip())}", styles["report_zh_body"]))
        story.append(Spacer(1, 10))

    story.append(Paragraph("Problem Type Summary / 问题统计", styles["report_heading"]))
    story.append(build_pie_chart_drawing(normalize_chart_slices(report.chart.slices)))
    story.append(Spacer(1, 8))

    summary_items = normalize_problem_summary(report.problem_summary)
    error_groups = group_errors_by_category_and_type(report.error_catalog)
    category_frequency = Counter(entry.category_key for entry in report.error_catalog)

    for item in summary_items:
        story.append(
            Paragraph(
                f"{item.severity_rank}. {escape(item.problem_type_zh)} [频率：{category_frequency[item.category_key]}，估计失分：{item.estimated_score_loss_percent:.0f}%]",
                styles["report_zh_subheading"],
            )
        )
        story.append(Paragraph(f"这是什么问题：{escape(item.what_it_is)}", styles["report_zh_body"]))
        story.append(Paragraph(f"为什么会拉低分数：{escape(item.why_it_hurts_score)}", styles["report_zh_body"]))
        story.append(Paragraph(f"学生为什么容易犯：{escape(item.why_students_make_it)}", styles["report_zh_body"]))
        story.append(Paragraph(f"以后如何避免：{escape(item.how_to_avoid)}", styles["report_zh_body"]))
        story.append(Spacer(1, 4))

        for subtype_key, entries in error_groups.get(item.category_key, []):
            subtype_zh, subtype_en = subtype_key
            story.append(
                Paragraph(
                    f"• {escape(subtype_zh)} ({escape(subtype_en)}) [频率：{len(entries)}]",
                    styles["report_zh_body"],
                )
            )
            for entry in entries:
                story.append(Paragraph(f"错误句子：{escape(entry.sentence_text)}", styles["report_zh_body"]))
                story.append(Paragraph(f"错误词/短语：{escape(entry.error_text)}", styles["report_zh_body"]))
                story.append(Paragraph(f"老师批注：{escape(entry.teacher_note.summary_zh)}", styles["report_zh_body"]))
                for block in entry.teacher_note.note_blocks:
                    story.append(Paragraph(escape(block.content_zh), styles["report_zh_body"]))
                story.append(Spacer(1, 2))
            story.append(Spacer(1, 4))
        story.append(Spacer(1, 6))

    story.append(Paragraph("Template Guidance / 写作模板与框架", styles["report_heading"]))
    task_type = get_task_type_definition(report.template_guidance.task_type_key)
    story.append(
        Paragraph(
            f"任务类型：{escape(task_type['label_zh'])} ({escape(task_type['label_en'])})",
            styles["report_zh_subheading"],
        )
    )
    story.append(Paragraph(f"对应真实题目形式：{escape(task_type['task_form_zh'])}", styles["report_zh_body"]))
    if task_type.get("question_forms_en"):
        story.append(
            Paragraph(
                f"常见出题方式：{escape(' / '.join(task_type['question_forms_en']))}",
                styles["report_essay"],
            )
        )
    story.append(Paragraph(f"结构重点：{escape(task_type['structure_focus_zh'])}", styles["report_zh_body"]))
    story.append(Paragraph(f"通用框架说明：{escape(task_type['overview_zh'])}", styles["report_zh_body"]))
    story.append(Paragraph(f"判定依据：{escape(report.template_guidance.task_type_reason_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"本题写作焦点：{escape(report.template_guidance.prompt_focus_zh)}", styles["report_zh_body"]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("第一级模板：通用任务框架", styles["report_subheading"]))
    for section in task_type.get("sections", []):
        story.append(Paragraph(escape(section["title_zh"]), styles["report_zh_subheading"]))
        story.append(Paragraph(f"作用：{escape(section['purpose_zh'])}", styles["report_zh_body"]))
        for point in section.get("planning_points_zh", []):
            story.append(Paragraph(f"• {escape(point)}", styles["report_zh_body"]))
        for group in section.get("sentence_groups", []):
            story.append(Paragraph(f"{escape(group['label_zh'])}：", styles["report_zh_body"]))
            for stem in group.get("stems_en", []):
                story.append(Paragraph(f"Example stem: {escape(stem)}", styles["report_essay"]))
        story.append(Spacer(1, 4))

    prompt_template = report.template_guidance.prompt_template
    story.append(Paragraph("第二级模板：本题定制框架", styles["report_subheading"]))
    story.append(Paragraph(f"本题类型识别：{escape(prompt_template.task_form_zh)}", styles["report_zh_body"]))
    story.append(
        Paragraph(
            f"对应常见题干：{escape(' / '.join(prompt_template.task_form_examples_en))}",
            styles["report_essay"],
        )
    )
    story.append(Paragraph(f"入题重述：{escape(prompt_template.prompt_reframing_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"规划提示：{escape(prompt_template.planning_note_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"引言策略：{escape(prompt_template.intro_strategy_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"主体段结构：{escape(prompt_template.body_structure_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"让步/反驳处理：{escape(prompt_template.concession_strategy_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"结尾收束方式：{escape(prompt_template.conclusion_strategy_zh)}", styles["report_zh_body"]))
    story.append(Paragraph("可选 thesis 写法：", styles["report_zh_body"]))
    for thesis in prompt_template.thesis_options_zh:
        story.append(Paragraph(f"• {escape(thesis)}", styles["report_zh_body"]))
    story.append(Spacer(1, 4))

    for paragraph in prompt_template.paragraph_plans:
        story.append(Paragraph(f"{escape(paragraph.title_zh)} [{escape(paragraph.paragraph_id)}]", styles["report_zh_subheading"]))
        story.append(Paragraph(f"段落目标：{escape(paragraph.purpose_zh)}", styles["report_zh_body"]))
        for point in paragraph.content_points_zh:
            story.append(Paragraph(f"• {escape(point)}", styles["report_zh_body"]))
        for stem in paragraph.sentence_stems_en:
            story.append(Paragraph(f"Example stem: {escape(stem)}", styles["report_essay"]))
        for example in paragraph.example_directions_zh:
            story.append(Paragraph(f"例子方向：{escape(example)}", styles["report_zh_body"]))
        story.append(Spacer(1, 4))
    story.append(Paragraph(f"灵活使用提示：{escape(prompt_template.flexibility_note_zh)}", styles["report_zh_body"]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("树状图：论证结构展开", styles["report_subheading"]))
    append_tree_outline(story, report.template_guidance.structure_tree, styles)
    story.append(Spacer(1, 8))

    story.append(Paragraph("小升级版", styles["report_heading"]))
    for paragraph in report.upgrades.minor.paragraphs:
        story.append(Paragraph(escape(paragraph), styles["report_essay"]))
        story.append(Spacer(1, 6))

    story.append(Paragraph("大升级版（接近 Band 9）", styles["report_heading"]))
    story.append(Paragraph(f"目标定位：{escape(report.upgrades.major.target_band_level_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"结构重组说明：{escape(report.upgrades.major.restructure_note_zh)}", styles["report_zh_body"]))
    story.append(Paragraph(f"字数：{report.upgrades.major.word_count}", styles["report_zh_body"]))
    story.append(Paragraph("新增论证/例子：", styles["report_zh_body"]))
    for item in report.upgrades.major.new_support_added_zh:
        story.append(Paragraph(f"• {escape(item)}", styles["report_zh_body"]))
    story.append(Spacer(1, 4))
    for paragraph in report.upgrades.major.paragraphs:
        story.append(
            Paragraph(
                f"{escape(paragraph.paragraph_role.title())} / {escape(paragraph.focus_zh)}",
                styles["report_zh_subheading"],
            )
        )
        markup = render_pdf_markup_from_fragments(fragments_from_upgrade(paragraph.fragments))
        story.append(Paragraph(markup, styles["report_essay"]))
        story.append(Spacer(1, 6))

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    doc.build(story)


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="report_title",
            parent=styles["Title"],
            fontName="STSong-Light",
            fontSize=18,
            leading=24,
            textColor=HexColor("#22323A"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_label",
            parent=styles["BodyText"],
            fontName="STSong-Light",
            fontSize=10,
            leading=14,
            textColor=HexColor("#6F7E86"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_meta",
            parent=styles["BodyText"],
            fontName="STSong-Light",
            fontSize=10,
            leading=14,
            textColor=HexColor("#6F7E86"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_heading",
            parent=styles["Heading2"],
            fontName="STSong-Light",
            fontSize=14,
            leading=20,
            textColor=HexColor("#31454D"),
            spaceBefore=8,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_subheading",
            parent=styles["Heading3"],
            fontName="STSong-Light",
            fontSize=12,
            leading=16,
            textColor=HexColor("#31454D"),
            spaceBefore=6,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_essay",
            parent=styles["BodyText"],
            fontName="STSong-Light",
            fontSize=10.5,
            leading=16,
            textColor=HexColor("#22323A"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_zh_body",
            parent=styles["BodyText"],
            fontName="STSong-Light",
            fontSize=10.5,
            leading=15,
            textColor=HexColor("#22323A"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="report_zh_subheading",
            parent=styles["BodyText"],
            fontName="STSong-Light",
            fontSize=12,
            leading=17,
            textColor=HexColor("#31454D"),
        )
    )
    return styles


def build_corrected_sentence_markup(correction) -> str:
    if correction.corrected_sentence_fragments:
        return render_pdf_markup_from_fragments(fragments_from_correction(correction.corrected_sentence_fragments))
    return escape(correction.corrected_sentence)


def append_tree_outline(story, node, styles, depth: int = 0) -> None:
    indent = "&nbsp;" * (depth * 4)
    prefix = "• " if depth else ""
    line = f"{indent}{prefix}{escape(node.label_zh)}"
    if node.note_zh:
        line += f"：{escape(node.note_zh)}"
    story.append(Paragraph(line, styles["report_zh_body"]))
    if node.sample_en:
        story.append(Paragraph(f"{indent}<i>{escape(node.sample_en)}</i>", styles["report_essay"]))
    for child in node.children:
        append_tree_outline(story, child, styles, depth + 1)


def group_canonical_errors_by_sentence(canonical_errors: list[CanonicalSentenceError]) -> dict[str, list[CanonicalSentenceError]]:
    grouped: dict[str, list[CanonicalSentenceError]] = defaultdict(list)
    for entry in canonical_errors:
        grouped[entry.sentence_id].append(entry)
    for entries in grouped.values():
        entries.sort(key=lambda item: (item.start, item.end, item.error_type_zh))
    return dict(grouped)


def group_errors_by_category_and_type(
    error_catalog: list[ErrorCatalogEntry],
) -> dict[str, list[tuple[tuple[str, str], list[ErrorCatalogEntry]]]]:
    grouped: dict[str, dict[tuple[str, str], list[ErrorCatalogEntry]]] = defaultdict(lambda: defaultdict(list))
    for entry in error_catalog:
        grouped[entry.category_key][(entry.error_type_zh, entry.error_type_en)].append(entry)

    ordered: dict[str, list[tuple[tuple[str, str], list[ErrorCatalogEntry]]]] = {}
    for category_key, subtypes in grouped.items():
        subtype_items = list(subtypes.items())
        for _, entries in subtype_items:
            entries.sort(key=lambda item: (item.sentence_number, item.start, item.end))
        subtype_items.sort(key=lambda item: (-len(item[1]), item[0][0]))
        ordered[category_key] = subtype_items
    return ordered


def build_pie_chart_drawing(chart_slices) -> Drawing:
    drawing = Drawing(260, 220)
    pie = Pie()
    pie.x = 30
    pie.y = 20
    pie.width = 160
    pie.height = 160
    pie.data = [slice_.value for slice_ in chart_slices]
    pie.labels = [""] * len(chart_slices)
    pie.slices.strokeColor = colors.white
    pie.slices.strokeWidth = 0.7
    pie.startAngle = 90
    pie.direction = "clockwise"
    for index, slice_ in enumerate(chart_slices):
        pie.slices[index].fillColor = HexColor(slice_.color)
    drawing.add(pie)

    total = sum(slice_.value for slice_ in chart_slices)
    start_angle = 90.0
    center_x = pie.x + pie.width / 2
    center_y = pie.y + pie.height / 2
    radius = pie.width / 2
    for slice_ in chart_slices:
        sweep = 360.0 * (slice_.value / total)
        mid_angle = math.radians(start_angle - sweep / 2.0)
        label_radius = radius * (0.78 if sweep >= 26 else 1.18)
        label_x = center_x + label_radius * math.cos(mid_angle)
        label_y = center_y + label_radius * math.sin(mid_angle)
        label = String(label_x, label_y, slice_.label_zh)
        label.fontName = "STSong-Light"
        label.fontSize = 9.5
        label.fillColor = HexColor("#22323A")
        label.textAnchor = "middle"
        drawing.add(label)
        start_angle -= sweep
    return drawing
