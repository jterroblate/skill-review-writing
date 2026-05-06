from __future__ import annotations

from copy import deepcopy
from difflib import SequenceMatcher
from typing import Any
import re


WORD_CHAR_PATTERN = re.compile(r"[A-Za-z0-9'-]")
WHITESPACE_PATTERN = re.compile(r"\s")
SENTENCE_FALLBACK_CORE_ISSUES = {
    "connector_scope",
    "logic_expression",
    "context_mismatch",
    "style_optimization",
    "argument_support",
    "task_response",
}
OVERSIZED_BROAD_ANCHOR_RATIO = 0.55
OVERSIZED_BROAD_ANCHOR_WORDS = 12


def consolidate_report_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Project model-authored canonical feedback into renderer/export fields.

    The model is responsible for diagnosis, teacher feedback, and editorial review.
    This module only repairs display anchors and builds the stable projections used
    by HTML, PDF, and CSV renderers.
    """

    report = deepcopy(payload)
    sentence_map = build_sentence_map(report)
    sentence_feedback = report.get("canonical_sentence_feedback") or []
    if not sentence_feedback:
        raise ValueError("canonical_sentence_feedback is required; legacy error_catalog authoring is no longer supported")

    canonical_errors = build_canonical_errors_from_sentence_feedback(sentence_feedback, sentence_map)
    report["canonical_errors"] = canonical_errors
    report["error_catalog"] = project_error_catalog(canonical_errors)
    report["essay"] = rebuild_essay_annotations(report.get("essay", {}), canonical_errors)
    report["corrections"] = build_corrections_from_sentence_feedback(sentence_feedback, sentence_map)
    return report


def build_sentence_map(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    mapping: dict[str, dict[str, Any]] = {}
    for paragraph in report.get("essay", {}).get("paragraphs", []):
        for sentence in paragraph.get("sentences", []):
            mapping[sentence["sentence_id"]] = sentence
    return mapping


def build_canonical_errors_from_sentence_feedback(
    sentence_feedback: list[dict[str, Any]],
    sentence_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    canonical_errors: list[dict[str, Any]] = []
    for feedback in sentence_feedback:
        sentence_id = feedback["sentence_id"]
        if sentence_id not in sentence_map:
            raise ValueError(f"canonical_sentence_feedback references unknown sentence_id: {sentence_id}")
        sentence = sentence_map[sentence_id]
        sentence_text = sentence["text"]
        for issue in feedback.get("editorial_review_draft", []):
            if not issue.get("keep", True) or issue.get("merged_into_issue_id"):
                continue
            teacher_note = issue.get("teacher_note")
            if not teacher_note:
                raise ValueError(f"kept issue {issue.get('issue_id')} must provide teacher_note")
            start, end, error_text, anchor_status = resolve_anchor_to_span(
                issue.get("anchor", {}),
                sentence_text,
                issue["core_issue_key"],
            )
            render_anchors = []
            if anchor_status == "resolved":
                render_anchors = resolve_render_anchors(issue.get("anchor", {}), sentence_text, start, end)
            canonical_errors.append(
                {
                    "sentence_id": sentence_id,
                    "correction_id": feedback["correction_id"],
                    "sentence_number": feedback["sentence_number"],
                    "core_issue_key": issue["core_issue_key"],
                    "explanation_level": issue["explanation_level"],
                    "display_category": issue["display_category"],
                    "category_key": issue["display_category"],
                    "is_primary": True,
                    "error_type_zh": issue["error_type_zh"],
                    "error_type_en": issue["error_type_en"],
                    "sentence_text": sentence_text,
                    "error_text": error_text,
                    "start": start,
                    "end": end,
                    "anchor_status": anchor_status,
                    "render_anchors": render_anchors,
                    "teacher_note": deepcopy(teacher_note),
                    "error_description_zh": teacher_note["summary_zh"],
                    "rule_explanation_zh": first_note_block(teacher_note, "rule"),
                    "usage_pattern_zh": first_note_block(teacher_note, "usage"),
                    "context_mismatch_zh": first_note_block(teacher_note, "context"),
                    "better_direction_zh": first_note_block(teacher_note, "direction"),
                    "revision_action_zh": None,
                }
            )
    canonical_errors.sort(key=lambda item: (item["sentence_number"], item["start"], item["end"], item["core_issue_key"]))
    return canonical_errors


def build_corrections_from_sentence_feedback(
    sentence_feedback: list[dict[str, Any]],
    sentence_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    corrections: list[dict[str, Any]] = []
    for feedback in sorted(sentence_feedback, key=lambda item: item["sentence_number"]):
        sentence_id = feedback["sentence_id"]
        if sentence_id not in sentence_map:
            raise ValueError(f"canonical_sentence_feedback references unknown sentence_id: {sentence_id}")
        original_text = str(sentence_map[sentence_id]["text"])
        corrected_sentence = str(feedback.get("corrected_sentence", "")).strip()
        fragments = choose_corrected_sentence_fragments(
            original_text,
            corrected_sentence,
            feedback.get("corrected_sentence_fragments") or [],
        )
        suggestions_zh = [str(item).strip() for item in feedback.get("suggested_revisions_zh", []) if str(item).strip()]
        show_revision_advice = bool(feedback.get("show_revision_advice", False) and suggestions_zh)
        corrections.append(
            {
                "sentence_id": sentence_id,
                "correction_id": feedback["correction_id"],
                "sentence_number": feedback["sentence_number"],
                "problems_found": str(feedback["problems_found_zh"]).strip(),
                "problems_found_zh": str(feedback["problems_found_zh"]).strip(),
                "show_revision_advice": show_revision_advice,
                "suggested_revisions": suggestions_zh if show_revision_advice else [],
                "suggested_revisions_zh": suggestions_zh if show_revision_advice else [],
                "reasons": [],
                "reasons_zh": [],
                "corrected_sentence": corrected_sentence,
                "corrected_sentence_note_zh": str(feedback.get("corrected_sentence_note_zh", "")).strip(),
                "corrected_sentence_fragments": fragments,
            }
        )
    return corrections


def choose_corrected_sentence_fragments(
    original_text: str,
    corrected_sentence: str,
    supplied_fragments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Use model fragments only when they actually mark the visible edits.

    The model may omit fragment-level highlighting or return one unhighlighted
    sentence. In that case the renderer should still highlight the changed
    parts, so we rebuild the fragments from a deterministic diff.
    """

    if not corrected_sentence:
        return []
    if fragments_match_text(supplied_fragments, corrected_sentence) and fragments_have_required_highlight(
        supplied_fragments,
        original_text,
        corrected_sentence,
    ):
        return supplied_fragments
    return build_corrected_sentence_fragments(original_text, corrected_sentence)


def fragments_match_text(fragments: list[dict[str, Any]], corrected_sentence: str) -> bool:
    if not fragments:
        return False
    return "".join(str(fragment.get("text", "")) for fragment in fragments) == corrected_sentence


def fragments_have_required_highlight(
    fragments: list[dict[str, Any]],
    original_text: str,
    corrected_sentence: str,
) -> bool:
    if original_text == corrected_sentence:
        return not any(bool(fragment.get("highlighted", False)) for fragment in fragments)
    return any(bool(fragment.get("highlighted", False)) for fragment in fragments)


def resolve_anchor_to_span(anchor: dict[str, Any], sentence_text: str, core_issue_key: str) -> tuple[int, int, str, str]:
    anchor_text = str(anchor.get("anchor_text") or "").strip()
    related = [str(item).strip() for item in anchor.get("related_anchor_texts") or [] if str(item).strip()]
    if not anchor_text and related:
        anchor_text = related[0]

    start = anchor.get("start")
    end = anchor.get("end")
    if isinstance(start, int) and isinstance(end, int) and 0 <= start < end <= len(sentence_text):
        current = sentence_text[start:end]
        if not anchor_text or current == anchor_text:
            resolved_start, resolved_end, resolved_text = finalize_span(sentence_text, start, end)
            if should_use_sentence_fallback(core_issue_key, sentence_text, resolved_start, resolved_end):
                return 0, len(sentence_text), sentence_text, "sentence_fallback"
            return resolved_start, resolved_end, resolved_text, "resolved"
        located = locate_anchor_with_context(sentence_text, anchor_text, anchor.get("left_context"), anchor.get("right_context"), start)
        if located:
            resolved_start, resolved_end, resolved_text = finalize_span(sentence_text, *located)
            if should_use_sentence_fallback(core_issue_key, sentence_text, resolved_start, resolved_end):
                return 0, len(sentence_text), sentence_text, "sentence_fallback"
            return resolved_start, resolved_end, resolved_text, "resolved"

    located = locate_anchor_with_context(sentence_text, anchor_text, anchor.get("left_context"), anchor.get("right_context"), 0)
    if located:
        resolved_start, resolved_end, resolved_text = finalize_span(sentence_text, *located)
        if should_use_sentence_fallback(core_issue_key, sentence_text, resolved_start, resolved_end):
            return 0, len(sentence_text), sentence_text, "sentence_fallback"
        return resolved_start, resolved_end, resolved_text, "resolved"

    for related_text in related:
        located = locate_anchor_with_context(sentence_text, related_text, None, None, 0)
        if located:
            resolved_start, resolved_end, resolved_text = finalize_span(sentence_text, *located)
            if should_use_sentence_fallback(core_issue_key, sentence_text, resolved_start, resolved_end):
                return 0, len(sentence_text), sentence_text, "sentence_fallback"
            return resolved_start, resolved_end, resolved_text, "resolved"

    if anchor_text:
        located = locate_error_text(sentence_text, anchor_text, 0)
        if located:
            resolved_start, resolved_end, resolved_text = finalize_span(sentence_text, *located)
            if should_use_sentence_fallback(core_issue_key, sentence_text, resolved_start, resolved_end):
                return 0, len(sentence_text), sentence_text, "sentence_fallback"
            return resolved_start, resolved_end, resolved_text, "resolved"

    if core_issue_key in SENTENCE_FALLBACK_CORE_ISSUES:
        return 0, len(sentence_text), sentence_text, "sentence_fallback"

    raise ValueError(
        f"Could not resolve anchor {anchor_text!r} in sentence {sentence_text!r}; "
        "local language issues must provide a stable anchor_text or valid offsets."
    )


def should_use_sentence_fallback(core_issue_key: str, sentence_text: str, start: int, end: int) -> bool:
    if core_issue_key not in SENTENCE_FALLBACK_CORE_ISSUES:
        return False
    span_length = max(0, end - start)
    if not sentence_text or span_length <= 0:
        return False
    ratio = span_length / len(sentence_text)
    word_count = len(re.findall(r"[A-Za-z0-9'-]+", sentence_text[start:end]))
    return ratio >= OVERSIZED_BROAD_ANCHOR_RATIO or word_count >= OVERSIZED_BROAD_ANCHOR_WORDS


def resolve_render_anchors(anchor: dict[str, Any], sentence_text: str, primary_start: int, primary_end: int) -> list[dict[str, Any]]:
    spans: list[tuple[int, int]] = [(primary_start, primary_end)]
    for related_text in anchor.get("related_anchor_texts") or []:
        text = str(related_text).strip()
        if not text:
            continue
        located = locate_anchor_with_context(sentence_text, text, None, None, primary_start)
        if located:
            start, end, _ = finalize_span(sentence_text, *located)
            spans.append((start, end))

    anchors: list[dict[str, Any]] = []
    seen: set[tuple[int, int]] = set()
    for start, end in sorted(spans):
        if start >= end or (start, end) in seen:
            continue
        seen.add((start, end))
        anchors.append({"start": start, "end": end, "text": sentence_text[start:end]})
    return anchors


def locate_anchor_with_context(
    sentence_text: str,
    anchor_text: str,
    left_context: str | None,
    right_context: str | None,
    preferred_start: int,
) -> tuple[int, int] | None:
    if not anchor_text:
        return None
    matches = list(re.finditer(re.escape(anchor_text), sentence_text))
    if not matches:
        return None
    if len(matches) == 1:
        match = matches[0]
        return match.start(), match.end()

    scored: list[tuple[int, int, int]] = []
    for match in matches:
        score = abs(match.start() - preferred_start)
        if left_context:
            actual_left = sentence_text[max(0, match.start() - len(left_context)) : match.start()]
            if left_context not in actual_left:
                score += 10_000
        if right_context:
            actual_right = sentence_text[match.end() : match.end() + len(right_context)]
            if right_context not in actual_right:
                score += 10_000
        scored.append((score, match.start(), match.end()))
    _, start, end = min(scored, key=lambda item: item[0])
    return start, end


def locate_error_text(sentence_text: str, error_text: str, preferred_start: int) -> tuple[int, int] | None:
    if not error_text:
        return None
    direct = sentence_text.find(error_text)
    if direct >= 0:
        return direct, direct + len(error_text)

    lowered_sentence = sentence_text.casefold()
    lowered_error = error_text.casefold()
    lowered = lowered_sentence.find(lowered_error)
    if lowered >= 0:
        return lowered, lowered + len(error_text)

    return None


def finalize_span(sentence_text: str, start: int, end: int) -> tuple[int, int, str]:
    start, end = trim_span_edges(sentence_text, start, end)
    if start < end and span_cuts_word(sentence_text, start, end):
        start, end = snap_span_to_word_boundaries(sentence_text, start, end)
        start, end = trim_span_edges(sentence_text, start, end)
    if start >= end:
        start, end = first_word_span(sentence_text)
    return start, end, sentence_text[start:end]


def span_cuts_word(sentence_text: str, start: int, end: int) -> bool:
    cuts_left = start > 0 and WORD_CHAR_PATTERN.match(sentence_text[start - 1]) and WORD_CHAR_PATTERN.match(sentence_text[start])
    cuts_right = end < len(sentence_text) and WORD_CHAR_PATTERN.match(sentence_text[end - 1]) and WORD_CHAR_PATTERN.match(sentence_text[end])
    return bool(cuts_left or cuts_right)


def snap_span_to_word_boundaries(sentence_text: str, start: int, end: int) -> tuple[int, int]:
    while start > 0 and WORD_CHAR_PATTERN.match(sentence_text[start - 1]) and WORD_CHAR_PATTERN.match(sentence_text[start]):
        start -= 1
    while end < len(sentence_text) and WORD_CHAR_PATTERN.match(sentence_text[end - 1]) and WORD_CHAR_PATTERN.match(sentence_text[end]):
        end += 1
    return start, end


def trim_span_edges(sentence_text: str, start: int, end: int) -> tuple[int, int]:
    start = max(0, min(start, len(sentence_text)))
    end = max(start, min(end, len(sentence_text)))
    while start < end and WHITESPACE_PATTERN.match(sentence_text[start]):
        start += 1
    while end > start and WHITESPACE_PATTERN.match(sentence_text[end - 1]):
        end -= 1
    return start, end


def first_word_span(sentence_text: str) -> tuple[int, int]:
    match = re.search(r"\S+", sentence_text)
    if not match:
        return 0, min(len(sentence_text), 1)
    return match.start(), match.end()


def project_error_catalog(canonical_errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    catalog: list[dict[str, Any]] = []
    for error in canonical_errors:
        teacher_note = error["teacher_note"]
        catalog.append(
            {
                "category_key": error["display_category"],
                "core_issue_key": error["core_issue_key"],
                "explanation_level": error["explanation_level"],
                "error_type_zh": error["error_type_zh"],
                "error_type_en": error["error_type_en"],
                "sentence_id": error["sentence_id"],
                "sentence_number": error["sentence_number"],
                "sentence_text": error["sentence_text"],
                "error_text": error["error_text"],
                "error_description": error["error_type_en"],
                "error_description_zh": teacher_note["summary_zh"],
                "teacher_note": deepcopy(teacher_note),
                "rule_explanation_zh": first_note_block(teacher_note, "rule"),
                "usage_pattern_zh": first_note_block(teacher_note, "usage"),
                "context_mismatch_zh": first_note_block(teacher_note, "context"),
                "better_direction_zh": first_note_block(teacher_note, "direction"),
                "location_label": f"Sentence {error['sentence_number']}, characters {error['start']}-{error['end']}",
                "start": error["start"],
                "end": error["end"],
                "anchor_status": error["anchor_status"],
            }
        )
    return catalog


def rebuild_essay_annotations(essay: dict[str, Any], canonical_errors: list[dict[str, Any]]) -> dict[str, Any]:
    rebuilt = deepcopy(essay)
    by_sentence: dict[str, list[dict[str, Any]]] = {}
    for error in canonical_errors:
        by_sentence.setdefault(error["sentence_id"], []).append(error)

    for paragraph in rebuilt.get("paragraphs", []):
        for sentence in paragraph.get("sentences", []):
            annotations: list[dict[str, Any]] = []
            for error in by_sentence.get(sentence["sentence_id"], []):
                if error.get("anchor_status") != "resolved":
                    continue
                anchors = error.get("render_anchors") or [{"start": error["start"], "end": error["end"]}]
                for anchor in anchors:
                    annotations.append(
                        {
                            "start": anchor["start"],
                            "end": anchor["end"],
                            "categories": [error["display_category"]],
                        }
                    )
            sentence["annotations"] = annotations
    return rebuilt


def build_corrected_sentence_fragments(original_text: str, corrected_text: str) -> list[dict[str, Any]]:
    corrected = corrected_text or ""
    if not corrected:
        return []
    if not original_text or original_text == corrected:
        return [{"text": corrected, "highlighted": False}]

    original_tokens = tokenize_for_diff(original_text)
    corrected_tokens = tokenize_for_diff(corrected)
    matcher = SequenceMatcher(a=original_tokens, b=corrected_tokens)

    fragments: list[dict[str, Any]] = []
    for opcode, _, _, b_start, b_end in matcher.get_opcodes():
        if opcode == "delete":
            continue
        segment = "".join(corrected_tokens[b_start:b_end])
        if not segment:
            continue
        highlighted = opcode != "equal"
        if fragments and fragments[-1]["highlighted"] == highlighted:
            fragments[-1]["text"] += segment
        else:
            fragments.append({"text": segment, "highlighted": highlighted})
    return fragments or [{"text": corrected, "highlighted": False}]


def tokenize_for_diff(text: str) -> list[str]:
    return re.findall(r"\S+\s*|\s+", text)


def first_note_block(teacher_note: dict[str, Any], kind: str) -> str | None:
    for block in teacher_note.get("note_blocks", []):
        if block.get("kind") == kind:
            return block.get("content_zh")
    return None
