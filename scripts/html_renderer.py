from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from annotation_layers import (
    flatten_canonical_errors,
    flatten_annotation_layers,
    fragments_from_correction,
    fragments_from_upgrade,
    render_html_from_fragments,
)
from correction_blocks import normalize_corrections
from export_writer import CATEGORY_LABELS_ZH, build_error_catalog_csv
from input_models import CanonicalSentenceError, ErrorCatalogEntry, ReportModel, RequestModel, flatten_sentences
from problem_summary import normalize_chart_slices, normalize_problem_summary
from template_guidance import get_task_type_definition


STYLE = """
:root {
  --bg: #f5f1ea;
  --card: #fffdf9;
  --ink: #22323a;
  --muted: #6f7e86;
  --line: #d9d4cb;
  --accent: #58727d;
  --active: #edf5f7;
  --err-other: #d9ecff;
  --from-original: #e4f2e6;
  --corrected: #fff2b8;
  --shadow: 0 18px 40px rgba(34, 50, 58, 0.08);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: linear-gradient(180deg, #f3efe8 0%, #f7f4ef 100%);
  color: var(--ink);
  font-family: Georgia, "Times New Roman", serif;
}
.report-shell {
  max-width: 1440px;
  margin: 0 auto;
  padding: 32px 24px 40px;
}
.report-header {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(220px, 0.65fr);
  gap: 18px;
  padding: 24px 28px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.92);
  box-shadow: var(--shadow);
}
.prompt-panel h1 {
  margin: 0 0 8px;
  font-size: 34px;
  font-weight: 700;
}
.prompt-label {
  display: inline-flex;
  padding: 5px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
  background: #eee7dc;
  color: var(--muted);
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.prompt-text {
  margin: 0;
  line-height: 1.8;
  font-size: 17px;
  white-space: pre-wrap;
}
.header-chart {
  border: 1px solid var(--line);
  border-radius: 18px;
  background: #faf6f0;
  padding: 14px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}
.header-chart h2 {
  margin: 0 0 8px;
  font-size: 16px;
}
.report-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 12px;
  color: var(--muted);
  font-size: 14px;
}
.meta-pill {
  padding: 6px 10px;
  border-radius: 999px;
  background: #f0ebe3;
}
.tab-list {
  display: flex;
  gap: 12px;
  margin: 22px 0 18px;
}
.tab-button {
  border: 1px solid var(--line);
  background: rgba(255, 253, 249, 0.85);
  color: var(--ink);
  border-radius: 999px;
  padding: 12px 18px;
  font-size: 16px;
  cursor: pointer;
}
.tab-button.active {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}
.report-tab {
  display: none;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.95);
  box-shadow: var(--shadow);
  padding: 20px;
}
.report-tab.active {
  display: block;
}
.score-panel {
  border: 1px solid var(--line);
  border-radius: 18px;
  background: #f9f5ee;
  margin-bottom: 18px;
  padding: 16px 18px;
}
.score-toggle, .export-button {
  border: none;
  background: var(--accent);
  color: #fff;
  border-radius: 999px;
  padding: 10px 16px;
  font-size: 14px;
  cursor: pointer;
}
.score-content {
  display: none;
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px dashed var(--line);
}
.score-content.visible {
  display: block;
}
.band-score {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 8px;
}
.score-zh {
  margin-top: 10px;
  color: #32484f;
}
.split-layout {
  display: grid;
  gap: 20px;
}
.split-layout.original-view {
  grid-template-columns: minmax(340px, 1fr) minmax(460px, 1.12fr);
  align-items: start;
}
.split-layout.summary-view {
  grid-template-columns: minmax(560px, 2fr) minmax(260px, 0.9fr);
}
.split-layout.upgrade-view {
  grid-template-columns: repeat(2, minmax(320px, 1fr));
}
.split-layout.template-view {
  grid-template-columns: repeat(2, minmax(320px, 1fr));
  margin-bottom: 20px;
}
.panel-card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 20px;
  padding: 18px 20px;
  min-height: 420px;
}
.original-stack {
  position: relative;
  padding-right: 6px;
}
.essay-paragraph {
  margin: 0 0 14px;
  line-height: 1.9;
  font-size: 18px;
}
.sentence-link {
  color: inherit;
  text-decoration: none;
  border-radius: 8px;
  padding: 2px 4px;
  transition: background 120ms ease, box-shadow 120ms ease;
}
.sentence-link:hover,
.sentence-link.active {
  background: var(--active);
  box-shadow: inset 0 0 0 1px rgba(88, 114, 125, 0.15);
}
.issue-token {
  cursor: help;
}
.corrected-change {
  background: var(--corrected);
  border-radius: 4px;
  padding: 0 1px;
}
.correction-panel {
  display: flex;
  flex-direction: column;
}
.correction-stack {
  overflow: auto;
  padding-right: 6px;
  scroll-behavior: smooth;
}
.correction-block {
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 16px;
  margin-bottom: 14px;
  background: #fffefb;
}
.correction-block.active {
  border-color: var(--accent);
  background: #f4f8f9;
  box-shadow: inset 0 0 0 1px rgba(88, 114, 125, 0.15);
}
.field-label {
  display: block;
  margin-bottom: 6px;
  color: var(--muted);
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.marked-text {
  line-height: 1.8;
  font-size: 17px;
}
.detail-block {
  margin-top: 14px;
}
.detail-list {
  margin: 8px 0 0 20px;
  padding: 0;
}
.zh-card {
  color: #42575f;
  background: #f3efe7;
  border-left: 3px solid #b9aa91;
  padding: 8px 10px;
  border-radius: 10px;
}
.err-other {
  background: var(--err-other);
  border-radius: 4px;
  padding: 0 1px;
}
.from-original {
  background: var(--from-original);
  border-radius: 4px;
  padding: 0 1px;
}
.error-point-list {
  display: grid;
  gap: 10px;
}
.error-point {
  border: 1px solid #e3ddd2;
  border-radius: 14px;
  padding: 12px;
  background: #fbf8f2;
}
.error-point-title {
  font-weight: 700;
  margin-bottom: 6px;
}
.summary-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}
.problem-card {
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 16px;
  margin-bottom: 14px;
  background: #fffefb;
}
.problem-rank {
  color: var(--accent);
  font-size: 13px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.subtype-group {
  margin-top: 14px;
  border-top: 1px dashed #d8d0c5;
  padding-top: 14px;
}
.subtype-title {
  font-weight: 700;
  margin-bottom: 8px;
}
.subtype-frequency {
  color: var(--muted);
  font-size: 13px;
}
.subtype-entry {
  border: 1px solid #e4ddd2;
  border-radius: 14px;
  background: #fcfaf6;
  padding: 12px;
  margin-top: 10px;
}
.entry-label {
  color: var(--muted);
  font-size: 12px;
  letter-spacing: 0.04em;
}
.chart-box {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 420px;
}
.chart-caption {
  margin-top: 12px;
  text-align: center;
  color: var(--muted);
}
.template-banner {
  border: 1px solid var(--line);
  border-radius: 20px;
  background: #faf6f0;
  padding: 18px 20px;
  margin-bottom: 18px;
}
.template-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 999px;
  background: #efe6d7;
  color: #42575f;
  font-size: 13px;
  margin-bottom: 12px;
}
.template-overview {
  margin: 0 0 10px;
  line-height: 1.8;
}
.template-section,
.template-plan-card {
  border: 1px solid #e4ddd2;
  border-radius: 16px;
  background: #fcfaf6;
  padding: 14px;
  margin-top: 12px;
}
.template-section h3,
.template-plan-card h3,
.tree-node-box h4 {
  margin: 0 0 8px;
}
.template-purpose {
  margin: 0 0 10px;
  color: #42575f;
}
.template-list,
.template-stem-list {
  margin: 0;
  padding-left: 20px;
}
.template-list li,
.template-stem-list li {
  margin-bottom: 6px;
  line-height: 1.7;
}
.template-stem-list {
  margin-top: 10px;
}
.template-plan-meta {
  color: var(--muted);
  font-size: 13px;
  margin-bottom: 8px;
}
.template-submeta {
  margin-top: 10px;
  color: #42575f;
  line-height: 1.7;
}
.template-form-list {
  margin: 10px 0 0;
  padding-left: 20px;
}
.stem-group {
  margin-top: 10px;
}
.stem-group-title {
  font-weight: 700;
  margin-bottom: 6px;
  color: #31454d;
}
.template-tree-shell {
  border: 1px solid #e4ddd2;
  border-radius: 18px;
  background: #fcfaf6;
  padding: 16px 18px;
}
.tree-list,
.tree-children {
  list-style: none;
  padding-left: 0;
  margin: 0;
}
.tree-item {
  position: relative;
  padding-left: 22px;
  margin-top: 12px;
}
.tree-item::before {
  content: "";
  position: absolute;
  left: 8px;
  top: -6px;
  bottom: -10px;
  border-left: 1px solid #cfbea5;
}
.tree-item::after {
  content: "";
  position: absolute;
  left: 8px;
  top: 24px;
  width: 10px;
  border-top: 1px solid #cfbea5;
}
.tree-item.root-item {
  padding-left: 0;
  margin-top: 0;
}
.tree-item.root-item::before,
.tree-item.root-item::after {
  display: none;
}
.tree-node-box {
  border: 1px solid #d9d0c4;
  border-radius: 14px;
  background: #fffdf9;
  padding: 12px 14px;
}
.tree-node-note {
  color: #42575f;
  line-height: 1.7;
}
.tree-node-sample {
  margin-top: 8px;
  color: #31454d;
  font-style: italic;
}
.tree-children {
  margin-left: 10px;
}
.upgrade-meta-box {
  border: 1px solid #dfd7ca;
  border-radius: 16px;
  background: #faf6ef;
  padding: 12px 14px;
  margin-bottom: 14px;
}
.upgrade-meta-box ul {
  margin: 8px 0 0;
  padding-left: 20px;
}
.paragraph-focus {
  margin: 0 0 8px;
  color: var(--muted);
  font-size: 14px;
}
.upgrade-paragraph {
  margin: 0 0 14px;
  line-height: 1.9;
  font-size: 18px;
}
@media (max-width: 980px) {
  .report-header,
  .split-layout.original-view,
  .split-layout.summary-view,
  .split-layout.template-view,
  .split-layout.upgrade-view {
    grid-template-columns: 1fr;
  }
  .correction-stack {
    max-height: none !important;
    min-height: 0 !important;
  }
}
"""


SCRIPT_TEMPLATE = """
(() => {
  const tabButtons = Array.from(document.querySelectorAll('[data-tab-target]'));
  const tabPanels = Array.from(document.querySelectorAll('.report-tab'));
  const sentenceLinks = Array.from(document.querySelectorAll('.sentence-link'));
  const correctionBlocks = Array.from(document.querySelectorAll('.correction-block'));
  const scoreToggle = document.querySelector('.score-toggle');
  const scoreContent = document.querySelector('.score-content');
  const originalPanel = document.getElementById('original-panel');
  const originalStack = document.getElementById('original-stack');
  const correctionPanel = document.getElementById('correction-panel');
  const correctionStack = document.getElementById('correction-stack');
  const exportButton = document.getElementById('export-error-csv');
  const csvPayload = __CSV_PAYLOAD__;
  const csvFilename = __CSV_FILENAME__;

  function activateTab(targetId) {
    tabButtons.forEach((button) => button.classList.toggle('active', button.dataset.tabTarget === targetId));
    tabPanels.forEach((panel) => panel.classList.toggle('active', panel.id === targetId));
    if (targetId === 'tab-original') syncPanels();
  }

  function activateSentence(sentenceId, correctionId) {
    sentenceLinks.forEach((link) => link.classList.toggle('active', link.id === sentenceId));
    correctionBlocks.forEach((block) => block.classList.toggle('active', block.id === correctionId));
  }

  function alignBlockToSentence(link, block) {
    if (!link || !block || !correctionStack || !originalStack) return;
    const leftViewportRect = originalStack.getBoundingClientRect();
    const desiredTop = Math.max(link.getBoundingClientRect().top - leftViewportRect.top, 0);
    const maxScrollTop = Math.max(correctionStack.scrollHeight - correctionStack.clientHeight, 0);
    const initialTop = Math.min(Math.max(block.offsetTop - desiredTop, 0), maxScrollTop);
    correctionStack.scrollTo({ top: initialTop, behavior: 'smooth' });

    window.requestAnimationFrame(() => {
      window.requestAnimationFrame(() => {
        const blockRect = block.getBoundingClientRect();
        const stackRect = correctionStack.getBoundingClientRect();
        const currentTop = blockRect.top - stackRect.top;
        const delta = currentTop - desiredTop;
        if (Math.abs(delta) > 1) {
          const correctedTop = Math.min(Math.max(correctionStack.scrollTop + delta, 0), maxScrollTop);
          correctionStack.scrollTo({ top: correctedTop, behavior: 'auto' });
        }
      });
    });
  }

  function syncPanels() {
    if (!originalPanel || !originalStack || !correctionPanel || !correctionStack) return;
    if (window.innerWidth <= 980) {
      correctionPanel.style.minHeight = '';
      originalStack.style.minHeight = '';
      correctionStack.style.minHeight = '';
      correctionStack.style.maxHeight = '';
      return;
    }
    const leftHeight = Math.max(originalStack.scrollHeight, 320);
    correctionPanel.style.minHeight = `${leftHeight}px`;
    originalStack.style.minHeight = `${leftHeight}px`;
    correctionStack.style.minHeight = `${Math.max(leftHeight - 84, 320)}px`;
    correctionStack.style.maxHeight = `${Math.max(leftHeight - 84, 320)}px`;
  }

  tabButtons.forEach((button) => {
    button.addEventListener('click', () => activateTab(button.dataset.tabTarget));
  });

  sentenceLinks.forEach((link) => {
    link.addEventListener('click', (event) => {
      event.preventDefault();
      const correctionId = link.dataset.correctionId;
      const block = document.getElementById(correctionId);
      activateSentence(link.id, correctionId);
      alignBlockToSentence(link, block);
    });
  });

  correctionBlocks.forEach((block) => {
    block.addEventListener('click', () => {
      activateSentence(block.dataset.sentenceId, block.id);
    });
  });

  if (scoreToggle && scoreContent) {
    scoreToggle.addEventListener('click', () => {
      scoreContent.classList.toggle('visible');
      syncPanels();
    });
  }

  if (exportButton) {
    exportButton.addEventListener('click', () => {
      const blob = new Blob([csvPayload], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = csvFilename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    });
  }

  if (window.ResizeObserver && originalPanel) {
    new ResizeObserver(syncPanels).observe(originalPanel);
  }
  window.addEventListener('resize', syncPanels);

  activateTab('tab-original');
  syncPanels();
})();
"""


def render_html_report(request: RequestModel, report: ReportModel, template_path: Path) -> str:
    corrections = normalize_corrections(report.corrections)
    summary_items = normalize_problem_summary(report.problem_summary)
    chart_slices = normalize_chart_slices(report.chart.slices)
    csv_text = build_error_catalog_csv(report.error_catalog)

    body = f"""
    <main class="report-shell">
      {render_header(request, chart_slices)}
      <nav class="tab-list" aria-label="Report sections">
        <button class="tab-button active" data-tab-target="tab-original">原文批改</button>
        <button class="tab-button" data-tab-target="tab-summary">问题总结</button>
        <button class="tab-button" data-tab-target="tab-template">模板句与框架</button>
        <button class="tab-button" data-tab-target="tab-upgrade">升级范文</button>
      </nav>
      {render_original_tab(report, corrections)}
      {render_summary_tab(summary_items, chart_slices, report.error_catalog)}
      {render_template_tab(report)}
      {render_upgrade_tab(report)}
    </main>
    """

    script = SCRIPT_TEMPLATE.replace("__CSV_PAYLOAD__", json.dumps(csv_text)).replace(
        "__CSV_FILENAME__", json.dumps("error_catalog.csv")
    )
    template = template_path.read_text(encoding="utf-8")
    return (
        template.replace("__REPORT_TITLE__", escape(request.essay_title or "IELTS Correction Report"))
        .replace("__EMBEDDED_STYLE__", STYLE.strip())
        .replace("__REPORT_BODY__", body.strip())
        .replace("__EMBEDDED_SCRIPT__", script.strip())
    )


def render_header(request: RequestModel, chart_slices) -> str:
    if not request.essay_title and not request.prompt_text:
        return ""
    prompt_html = ""
    if request.prompt_text:
        prompt_html = (
            "<div class=\"prompt-label\">作文命题</div>"
            f"<p class=\"prompt-text\">{escape(request.prompt_text)}</p>"
        )
    title_html = f"<h1>{escape(request.essay_title)}</h1>" if request.essay_title else ""
    meta = []
    if request.student_name:
        meta.append(f"<span class=\"meta-pill\">学生：{escape(request.student_name)}</span>")
    meta.append("<span class=\"meta-pill\">标题区已显示作文题目/命题</span>")
    return f"""
    <header class="report-header">
      <section class="prompt-panel">
        {title_html}
        {prompt_html}
        <div class="report-meta">{''.join(meta)}</div>
      </section>
      <aside class="header-chart">
        <h2>错误分布图</h2>
        {render_pie_chart_svg(chart_slices, size=180, radius=64, label_font_size=11)}
      </aside>
    </header>
    """


def render_teacher_note_html(entry: CanonicalSentenceError) -> str:
    parts = [f'<div class="zh-card">{escape(entry.teacher_note.summary_zh)}</div>']
    for block in entry.teacher_note.note_blocks:
        parts.append(f'<div class="zh-card" style="margin-top:8px;">{escape(block.content_zh)}</div>')
    return "".join(parts)


def render_error_point_html(entry: CanonicalSentenceError) -> str:
    return f"""
            <div class="error-point">
              <div class="error-point-title">错误点：{escape(entry.error_type_zh)}</div>
              <div><span class="entry-label">错误词/短语</span><br>{escape(entry.error_text)}</div>
              <div style="margin-top:8px;">{render_teacher_note_html(entry)}</div>
            </div>
            """


def render_original_tab(report: ReportModel, corrections) -> str:
    sentences = flatten_sentences(report.essay)
    sentence_map = {sentence.sentence_id: sentence for sentence in sentences}
    errors_by_sentence: dict[str, list[CanonicalSentenceError]] = defaultdict(list)
    for entry in report.canonical_errors:
        errors_by_sentence[entry.sentence_id].append(entry)

    essay_html_parts = []
    for paragraph in report.essay.paragraphs:
        paragraph_parts = []
        for sentence in paragraph.sentences:
            rendered = render_html_from_fragments(
                flatten_canonical_errors(sentence.text, errors_by_sentence.get(sentence.sentence_id, []))
            )
            paragraph_parts.append(
                f"<a href=\"#{sentence.correction_id}\" id=\"{sentence.sentence_id}\" class=\"sentence-link\" "
                f"data-correction-id=\"{sentence.correction_id}\">{rendered}</a>"
            )
        essay_html_parts.append(f"<p class=\"essay-paragraph\">{' '.join(paragraph_parts)}</p>")

    correction_html_parts = []
    for correction in corrections:
        sentence = sentence_map[correction.sentence_id]
        original_html = render_html_from_fragments(
            flatten_canonical_errors(sentence.text, errors_by_sentence.get(correction.sentence_id, []))
        )
        error_points_html = "".join(
            render_error_point_html(entry)
            for entry in sorted(errors_by_sentence.get(correction.sentence_id, []), key=lambda item: (item.start, item.end))
        )
        suggestions = "".join(f"<li>{escape(zh_item)}</li>" for zh_item in correction.suggested_revisions_zh)
        suggestion_block = ""
        if correction.show_revision_advice and correction.suggested_revisions_zh:
            suggestion_block = f"""
              <div class="detail-block">
                <span class="field-label">修改建议</span>
                <ol class="detail-list">{suggestions}</ol>
              </div>
            """
        corrected_fragments = fragments_from_correction(correction.corrected_sentence_fragments)
        corrected_html = (
            render_html_from_fragments(corrected_fragments)
            if corrected_fragments
            else escape(correction.corrected_sentence)
        )
        reasons_block = ""
        if correction.reasons_zh:
            reasons_block = f"""
              <div class="detail-block">
                <span class="field-label">老师补充</span>
                <ol class="detail-list">{"".join(f"<li>{escape(reason)}</li>" for reason in correction.reasons_zh)}</ol>
              </div>
            """
        correction_html_parts.append(
            f"""
            <article class="correction-block" id="{correction.correction_id}" data-sentence-id="{correction.sentence_id}">
              <h3>句子 {correction.sentence_number}</h3>
              <div class="detail-block">
                <span class="field-label">原句</span>
                <div class="marked-text">{original_html}</div>
              </div>
              <div class="detail-block">
                <span class="field-label">错误总评</span>
                <div class="zh-card">{escape(correction.problems_found_zh)}</div>
              </div>
              <div class="detail-block">
                <span class="field-label">具体错误点</span>
                <div class="error-point-list">{error_points_html or '<div class="zh-card">本句没有记录更细的错误点。</div>'}</div>
              </div>
              {suggestion_block}
              {reasons_block}
              <div class="detail-block">
                <span class="field-label">修改后句子</span>
                <div class="marked-text">{corrected_html}</div>
                {render_corrected_sentence_note(correction.corrected_sentence_note_zh)}
              </div>
            </article>
            """
        )

    score_panel = f"""
    <section class="score-panel">
      <button class="score-toggle" type="button">点击查看评分</button>
      <div class="score-content">
        <div class="band-score">Overall Band: {report.initial_score.overall_band:.1f}</div>
        <div class="score-zh">{escape(report.initial_score.explanation_zh)}</div>
      </div>
    </section>
    """

    return f"""
    <section class="report-tab active" id="tab-original">
      {score_panel}
      <div class="split-layout original-view">
        <section class="panel-card" id="original-panel">
          <h2>原文批改</h2>
          <div class="original-stack" id="original-stack">
            {''.join(essay_html_parts)}
          </div>
        </section>
        <section class="panel-card correction-panel" id="correction-panel">
          <h2>逐句批改</h2>
          <div class="correction-stack" id="correction-stack">
            {''.join(correction_html_parts)}
          </div>
        </section>
      </div>
    </section>
    """



def render_corrected_sentence_note(note: str) -> str:
    stripped = note.strip()
    if not stripped:
        return ""
    return f'<div class="zh-card" style="margin-top:8px;">{escape(stripped)}</div>'

def render_summary_tab(summary_items, chart_slices, error_catalog: list[ErrorCatalogEntry]) -> str:
    summary_cards = []
    category_frequency = Counter(entry.category_key for entry in error_catalog)
    subtype_frequency = Counter((entry.category_key, entry.error_type_zh) for entry in error_catalog)
    grouped_by_category: dict[str, dict[str, list[ErrorCatalogEntry]]] = defaultdict(lambda: defaultdict(list))
    for entry in error_catalog:
        grouped_by_category[entry.category_key][entry.error_type_zh].append(entry)

    for item in summary_items:
        subtype_sections = []
        subtype_map = grouped_by_category.get(item.category_key, {})
        ordered_subtypes = sorted(
            subtype_map.items(),
            key=lambda pair: (-subtype_frequency[(item.category_key, pair[0])], pair[0]),
        )
        for subtype_name, entries in ordered_subtypes:
            entry_html = "".join(
                f"""
                <div class="subtype-entry">
                  <div><span class="entry-label">错误句子</span><br>{escape(entry.sentence_text)}</div>
                  <div style="margin-top:8px;"><span class="entry-label">错误词/短语</span><br>{escape(entry.error_text)}</div>
                  <div style="margin-top:8px;"><span class="entry-label">老师批注</span>{render_teacher_note_html(entry)}</div>
                </div>
                """
                for entry in sorted(entries, key=lambda current: (current.sentence_number, current.start, current.end))
            )
            subtype_sections.append(
                f"""
                <section class="subtype-group">
                  <div class="subtype-title">{escape(subtype_name)}</div>
                  <div class="subtype-frequency">频率：{subtype_frequency[(item.category_key, subtype_name)]}</div>
                  {entry_html}
                </section>
                """
            )

        summary_cards.append(
            f"""
            <article class="problem-card">
              <div class="problem-rank">第 {item.severity_rank} 位重点问题</div>
              <h3>{escape(item.problem_type_zh)}（频率：{category_frequency[item.category_key]}）</h3>
              <div class="zh-card">{escape(item.what_it_is)}</div>
              <div class="zh-card" style="margin-top:10px;">为什么会拉低分数：{escape(item.why_it_hurts_score)}</div>
              <div class="zh-card" style="margin-top:10px;">学生为什么容易犯：{escape(item.why_students_make_it)}</div>
              <div class="zh-card" style="margin-top:10px;">如何避免：{escape(item.how_to_avoid)}</div>
              {''.join(subtype_sections)}
            </article>
            """
        )
    return f"""
    <section class="report-tab" id="tab-summary">
      <div class="split-layout summary-view">
        <section class="panel-card">
          <div class="summary-actions">
            <button class="export-button" id="export-error-csv" type="button">导出错误明细 CSV</button>
          </div>
          <h2>问题总结</h2>
          {''.join(summary_cards)}
        </section>
        <section class="panel-card chart-box">
          <div>
            {render_pie_chart_svg(chart_slices)}
            <div class="chart-caption">错误先按大类排序，再按子类频率与严重性展开。</div>
          </div>
        </section>
      </div>
    </section>
    """


def render_template_tab(report: ReportModel) -> str:
    task_type = get_task_type_definition(report.template_guidance.task_type_key)
    generic_sections_html = []
    for section in task_type.get("sections", []):
        planning_points = "".join(f"<li>{escape(point)}</li>" for point in section.get("planning_points_zh", []))
        sentence_groups = []
        for group in section.get("sentence_groups", []):
            stems = "".join(f"<li>{escape(stem)}</li>" for stem in group.get("stems_en", []))
            sentence_groups.append(
                f"""
                <div class="stem-group">
                  <div class="stem-group-title">{escape(group['label_zh'])}</div>
                  <ul class="template-stem-list">{stems}</ul>
                </div>
                """
            )
        generic_sections_html.append(
            f"""
            <section class="template-section">
              <h3>{escape(section['title_zh'])}</h3>
              <p class="template-purpose">{escape(section['purpose_zh'])}</p>
              <div class="zh-card">规划要点</div>
              <ul class="template-list">{planning_points}</ul>
              <div class="zh-card" style="margin-top:10px;">可借鉴的高级句式</div>
              {''.join(sentence_groups)}
            </section>
            """
        )

    prompt_template = report.template_guidance.prompt_template
    thesis_options = "".join(f"<li>{escape(item)}</li>" for item in prompt_template.thesis_options_zh)
    paragraph_plan_html = []
    for paragraph in prompt_template.paragraph_plans:
        content_points = "".join(f"<li>{escape(point)}</li>" for point in paragraph.content_points_zh)
        stems = "".join(f"<li>{escape(stem)}</li>" for stem in paragraph.sentence_stems_en)
        examples = "".join(f"<li>{escape(example)}</li>" for example in paragraph.example_directions_zh)
        stems_block = (
            f"<div class=\"zh-card\" style=\"margin-top:10px;\">可用句型</div><ul class=\"template-stem-list\">{stems}</ul>"
            if stems
            else ""
        )
        examples_block = (
            f"<div class=\"zh-card\" style=\"margin-top:10px;\">可展开的例子方向</div><ul class=\"template-list\">{examples}</ul>"
            if examples
            else ""
        )
        paragraph_plan_html.append(
            f"""
            <section class="template-plan-card">
              <h3>{escape(paragraph.title_zh)}</h3>
              <div class="template-plan-meta">{escape(paragraph.paragraph_id)}</div>
              <div class="zh-card">{escape(paragraph.purpose_zh)}</div>
              <div class="zh-card" style="margin-top:10px;">本段要写什么</div>
              <ul class="template-list">{content_points}</ul>
              {stems_block}
              {examples_block}
            </section>
            """
        )

    return f"""
    <section class="report-tab" id="tab-template">
      <section class="template-banner">
        <div class="template-badge">{escape(task_type['label_zh'])} | {escape(task_type['label_en'])}</div>
        <p class="template-overview">{escape(task_type['overview_zh'])}</p>
        <div class="zh-card">真实题型形式：{escape(task_type.get('task_form_zh', ''))}</div>
        <ul class="template-form-list">{"".join(f"<li>{escape(form)}</li>" for form in task_type.get("question_forms_en", []))}</ul>
        <div class="zh-card" style="margin-top:10px;">该题型的结构重点：{escape(task_type.get('structure_focus_zh', ''))}</div>
        <div class="zh-card">判定依据：{escape(report.template_guidance.task_type_reason_zh)}</div>
        <div class="zh-card" style="margin-top:10px;">本题写作焦点：{escape(report.template_guidance.prompt_focus_zh)}</div>
      </section>
      <div class="split-layout template-view">
        <section class="panel-card">
          <h2>第一级模板：通用任务框架</h2>
          {''.join(generic_sections_html)}
        </section>
        <section class="panel-card">
          <h2>第二级模板：本题定制框架</h2>
          <div class="zh-card">本题归属题型：{escape(prompt_template.task_form_zh)}</div>
          <ul class="template-form-list">{"".join(f"<li>{escape(form)}</li>" for form in prompt_template.task_form_examples_en)}</ul>
          <div class="zh-card">{escape(prompt_template.prompt_reframing_zh)}</div>
          <div class="zh-card" style="margin-top:10px;">规划提示：{escape(prompt_template.planning_note_zh)}</div>
          <div class="zh-card" style="margin-top:10px;">引言策略：{escape(prompt_template.intro_strategy_zh)}</div>
          <div class="zh-card" style="margin-top:10px;">主体结构：{escape(prompt_template.body_structure_zh)}</div>
          <div class="zh-card" style="margin-top:10px;">让步 / 反驳处理：{escape(prompt_template.concession_strategy_zh)}</div>
          <div class="zh-card" style="margin-top:10px;">结尾收束方式：{escape(prompt_template.conclusion_strategy_zh)}</div>
          <div class="zh-card" style="margin-top:10px;">可选 thesis 写法</div>
          <ul class="template-list">{thesis_options}</ul>
          {''.join(paragraph_plan_html)}
          <div class="zh-card" style="margin-top:12px;">灵活使用提示：{escape(prompt_template.flexibility_note_zh)}</div>
        </section>
      </div>
      <section class="panel-card">
        <h2>树状图：论证结构展开</h2>
        <div class="template-tree-shell">
          <ul class="tree-list">
            {render_tree_node(report.template_guidance.structure_tree, is_root=True)}
          </ul>
        </div>
      </section>
    </section>
    """


def render_upgrade_tab(report: ReportModel) -> str:
    minor_html = "".join(
        f"<p class=\"upgrade-paragraph\">{escape(paragraph)}</p>" for paragraph in report.upgrades.minor.paragraphs
    )
    major_note_items = "".join(f"<li>{escape(item)}</li>" for item in report.upgrades.major.new_support_added_zh)
    major_meta_html = f"""
      <div class="upgrade-meta-box">
        <div class="zh-card">目标水平：{escape(report.upgrades.major.target_band_level_zh)}</div>
        <div class="zh-card" style="margin-top:10px;">重构说明：{escape(report.upgrades.major.restructure_note_zh)}</div>
        <div class="zh-card" style="margin-top:10px;">实际字数：{report.upgrades.major.word_count} 词</div>
        <div class="zh-card" style="margin-top:10px;">新增或补强的论证内容</div>
        <ul>{major_note_items}</ul>
      </div>
    """
    major_html_parts = []
    for paragraph in report.upgrades.major.paragraphs:
        rendered = render_html_from_fragments(fragments_from_upgrade(paragraph.fragments))
        major_html_parts.append(
            f"<div class=\"paragraph-focus\">{escape(paragraph.focus_zh)}</div><p class=\"upgrade-paragraph\">{rendered}</p>"
        )
    return f"""
    <section class="report-tab" id="tab-upgrade">
      <div class="split-layout upgrade-view">
        <section class="panel-card">
          <h2>小升级版</h2>
          {minor_html}
        </section>
        <section class="panel-card">
          <h2>大升级版（接近 Band 9）</h2>
          {major_meta_html}
          {''.join(major_html_parts)}
        </section>
      </div>
    </section>
    """


def render_tree_node(node, *, is_root: bool = False) -> str:
    note_html = f"<div class=\"tree-node-note\">{escape(node.note_zh)}</div>" if node.note_zh else ""
    sample_html = f"<div class=\"tree-node-sample\">{escape(node.sample_en)}</div>" if node.sample_en else ""
    children_html = ""
    if node.children:
        children_html = "<ul class=\"tree-children\">" + "".join(render_tree_node(child) for child in node.children) + "</ul>"
    root_class = " root-item" if is_root else ""
    return (
        f"<li class=\"tree-item{root_class}\">"
        f"<div class=\"tree-node-box\"><h4>{escape(node.label_zh)}</h4>{note_html}{sample_html}</div>"
        f"{children_html}"
        f"</li>"
    )


def render_pie_chart_svg(chart_slices, size: int = 300, radius: int = 110, label_font_size: int = 13) -> str:
    cx = size / 2
    cy = size / 2
    total = sum(slice_.value for slice_ in chart_slices)
    start_angle = -90.0
    segments = []
    labels = []
    for slice_ in chart_slices:
        sweep = 360.0 * (slice_.value / total)
        end_angle = start_angle + sweep
        path = pie_slice_path(cx, cy, radius, start_angle, end_angle)
        segments.append(
            f"<path d=\"{path}\" fill=\"{slice_.color}\" stroke=\"#fffdf9\" stroke-width=\"2\"></path>"
        )
        mid_angle = math.radians(start_angle + sweep / 2.0)
        label_radius = radius * (0.72 if sweep >= 26 else 1.1)
        lx = cx + label_radius * math.cos(mid_angle)
        ly = cy + label_radius * math.sin(mid_angle)
        labels.append(
            f"<text x=\"{lx:.2f}\" y=\"{ly:.2f}\" text-anchor=\"middle\" dominant-baseline=\"middle\" "
            f"font-size=\"{label_font_size}\" fill=\"#22323a\">{escape(slice_.label_zh)}</text>"
        )
        start_angle = end_angle
    return (
        f"<svg width=\"{size}\" height=\"{size}\" viewBox=\"0 0 {size} {size}\" role=\"img\" aria-label=\"Problem summary pie chart\">"
        + "".join(segments)
        + "".join(labels)
        + "</svg>"
    )


def pie_slice_path(cx: float, cy: float, radius: float, start_deg: float, end_deg: float) -> str:
    start_rad = math.radians(start_deg)
    end_rad = math.radians(end_deg)
    x1 = cx + radius * math.cos(start_rad)
    y1 = cy + radius * math.sin(start_rad)
    x2 = cx + radius * math.cos(end_rad)
    y2 = cy + radius * math.sin(end_rad)
    large_arc = 1 if (end_deg - start_deg) > 180 else 0
    return f"M {cx} {cy} L {x1:.2f} {y1:.2f} A {radius} {radius} 0 {large_arc} 1 {x2:.2f} {y2:.2f} Z"
