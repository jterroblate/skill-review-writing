from __future__ import annotations

from dataclasses import dataclass
from html import escape
from xml.sax.saxutils import escape as xml_escape

from input_models import AnnotationSpan, CanonicalSentenceError, CorrectionTextFragment, UpgradeFragment


ERR_OTHER_COLOR = "#d9ecff"
FROM_ORIGINAL_COLOR = "#e4f2e6"
CORRECTED_HIGHLIGHT_COLOR = "#fff2b8"


@dataclass
class RenderFragment:
    text: str
    spelling: bool = False
    grammar: bool = False
    other: bool = False
    from_original: bool = False
    corrected: bool = False
    issue_titles: tuple[str, ...] = ()


def flatten_annotation_layers(text: str, annotations: list[AnnotationSpan]) -> list[RenderFragment]:
    if not annotations:
        return [RenderFragment(text=text)]

    boundaries = {0, len(text)}
    for annotation in annotations:
        boundaries.add(annotation.start)
        boundaries.add(annotation.end)
    ordered = sorted(boundaries)
    fragments: list[RenderFragment] = []

    for start, end in zip(ordered, ordered[1:]):
        if start == end:
            continue
        segment = text[start:end]
        if not segment:
            continue
        categories: set[str] = set()
        for annotation in annotations:
            if annotation.start <= start and end <= annotation.end:
                categories.update(annotation.categories)
        fragment = RenderFragment(
            text=segment,
            spelling="spelling" in categories,
            grammar="grammar" in categories,
            other="other" in categories,
            from_original="from_original" in categories,
        )
        if fragments and _same_style(fragments[-1], fragment):
            fragments[-1].text += fragment.text
        else:
            fragments.append(fragment)
    return fragments


def fragments_from_upgrade(upgrade_fragments: list[UpgradeFragment]) -> list[RenderFragment]:
    fragments: list[RenderFragment] = []
    for fragment in upgrade_fragments:
        current = RenderFragment(text=fragment.text, from_original=fragment.from_original)
        if fragments and _same_style(fragments[-1], current):
            fragments[-1].text += current.text
        else:
            fragments.append(current)
    return fragments


def fragments_from_correction(correction_fragments: list[CorrectionTextFragment]) -> list[RenderFragment]:
    fragments: list[RenderFragment] = []
    for fragment in correction_fragments:
        current = RenderFragment(text=fragment.text, corrected=fragment.highlighted)
        if fragments and _same_style(fragments[-1], current):
            fragments[-1].text += current.text
        else:
            fragments.append(current)
    return fragments


def flatten_canonical_errors(text: str, errors: list[CanonicalSentenceError]) -> list[RenderFragment]:
    if not errors:
        return [RenderFragment(text=text)]

    boundaries = {0, len(text)}
    for error in errors:
        for start, end in _error_render_spans(error):
            boundaries.add(start)
            boundaries.add(end)
    ordered = sorted(boundaries)
    fragments: list[RenderFragment] = []

    for start, end in zip(ordered, ordered[1:]):
        if start == end:
            continue
        segment = text[start:end]
        if not segment:
            continue
        display_categories: set[str] = set()
        issue_titles: list[str] = []
        for error in errors:
            if any(span_start <= start and end <= span_end for span_start, span_end in _error_render_spans(error)):
                display_categories.add(error.display_category)
                if error.error_type_zh not in issue_titles:
                    issue_titles.append(error.error_type_zh)
        fragment = RenderFragment(
            text=segment,
            spelling="spelling" in display_categories,
            grammar="grammar" in display_categories,
            other="other" in display_categories,
            issue_titles=tuple(issue_titles),
        )
        if fragments and _same_style(fragments[-1], fragment):
            fragments[-1].text += fragment.text
        else:
            fragments.append(fragment)
    return fragments


def _error_render_spans(error: CanonicalSentenceError) -> list[tuple[int, int]]:
    anchors = error.render_anchors or []
    spans = [(anchor.start, anchor.end) for anchor in anchors]
    if not spans:
        spans = [(error.start, error.end)]
    return spans


def render_html_from_fragments(fragments: list[RenderFragment]) -> str:
    return "".join(_wrap_html(fragment) for fragment in fragments)


def render_pdf_markup_from_fragments(fragments: list[RenderFragment]) -> str:
    return "".join(_wrap_pdf(fragment) for fragment in fragments)


def _same_style(left: RenderFragment, right: RenderFragment) -> bool:
    return (
        left.spelling == right.spelling
        and left.grammar == right.grammar
        and left.other == right.other
        and left.from_original == right.from_original
        and left.corrected == right.corrected
        and left.issue_titles == right.issue_titles
    )


def _wrap_html(fragment: RenderFragment) -> str:
    payload = escape(fragment.text).replace("\n", "<br>")
    if fragment.spelling:
        payload = f"<strong>{payload}</strong>"
    if fragment.grammar:
        payload = f"<u>{payload}</u>"
    if fragment.other:
        payload = f"<span class=\"err-other\">{payload}</span>"
    if fragment.from_original:
        payload = f"<span class=\"from-original\">{payload}</span>"
    if fragment.corrected:
        payload = f"<span class=\"corrected-change\">{payload}</span>"
    title = _build_issue_title(fragment)
    if title:
        payload = f"<span class=\"issue-token\" title=\"{escape(title)}\">{payload}</span>"
    return payload


def _wrap_pdf(fragment: RenderFragment) -> str:
    payload = xml_escape(fragment.text).replace("\n", "<br/>")
    if fragment.spelling:
        payload = f"<b>{payload}</b>"
    if fragment.grammar:
        payload = f"<u>{payload}</u>"
    if fragment.other:
        payload = f"<font backColor=\"{ERR_OTHER_COLOR}\">{payload}</font>"
    if fragment.from_original:
        payload = f"<font backColor=\"{FROM_ORIGINAL_COLOR}\">{payload}</font>"
    if fragment.corrected:
        payload = f"<font backColor=\"{CORRECTED_HIGHLIGHT_COLOR}\">{payload}</font>"
    return payload


def _build_issue_title(fragment: RenderFragment) -> str:
    if fragment.issue_titles:
        return " / ".join(fragment.issue_titles)
    labels: list[str] = []
    if fragment.spelling:
        labels.append("拼写错误")
    if fragment.grammar:
        labels.append("语法错误")
    if fragment.other:
        labels.append("其他问题")
    if fragment.from_original:
        labels.append("源自原文思路")
    if fragment.corrected:
        labels.append("修改后高亮")
    return " / ".join(labels)
