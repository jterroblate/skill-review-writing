from __future__ import annotations

import re
from typing import Iterable

from input_models import CanonicalSentenceError, CorrectionBlock, ReportModel


WORD_CHAR_PATTERN = re.compile(r"[A-Za-z0-9'-]")
SENTENCE_FALLBACK_CORE_ISSUES = {
    "connector_scope",
    "logic_expression",
    "context_mismatch",
    "style_optimization",
    "argument_support",
    "task_response",
}
BROAD_EDIT_COVERAGE_CORE_ISSUES = set(SENTENCE_FALLBACK_CORE_ISSUES)
OVERSIZED_ANCHOR_RATIO = 0.55
OVERSIZED_ANCHOR_WORDS = 12
LOCAL_ANCHOR_CORE_ISSUES = {
    "spelling",
    "subject_verb_agreement",
    "verb_form",
    "countability",
    "article_determiner",
    "there_be_misuse",
    "collocation",
    "register",
    "punctuation",
    "word_choice",
}

TEMPLATE_PHRASES = (
    "这里的核心问题是",
    "更自然的表达方向",
    "本句围绕",
    "定点调整",
    "固定篇章短语不能随意",
    "记整块连接词",
    "不要只凭中文",
    "以后看到这类",
    "局部规律做了",
    "这句话有多处中式搭配和词形问题",
    "建议按英文常用表达重新组织",
    "而不是逐词翻译",
    "先确定主语和谓语",
    "像 `take place of`",
    "study ways 这类表达",
    "整体表达需要重组",
)
GENERIC_CORRECTED_NOTE_PHRASES = (
    "修改后句子更准确",
    "更符合 IELTS",
    "更符合雅思",
    "更符合议论文语气",
    "表达更准确",
    "表达更自然",
    "表达更清晰",
    "句子更准确",
    "句子更自然",
)
ENGLISH_STUDENT_FEEDBACK_PHRASES = (
    "This sentence has issues",
    "Fix the form",
    "Check whether",
    "Use the more natural phrase",
    "shown in the corrected sentence",
    "The corrected sentence uses",
    "more accurate and formal IELTS-style",
    "Spelling: fix",
    "has a noun form or determiner problem",
)
CHINESE_CHAR_PATTERN = re.compile(r"[\u4e00-\u9fff]")
ENGLISH_WORD_PATTERN = re.compile(r"\b[A-Za-z][A-Za-z'-]*\b")


def validate_report_quality(report: ReportModel) -> None:
    """Fail fast on render-ready data that still looks templated or has bad anchors.

    This gate intentionally does not generate or rewrite student-facing content.
    It only prevents obvious quality regressions from being rendered.
    """

    problems: list[str] = []
    errors_by_sentence = group_errors_by_sentence(report.canonical_errors)
    for error in report.canonical_errors:
        problems.extend(validate_anchor(error))
        problems.extend(validate_teacher_note(error))
    for correction in report.corrections:
        problems.extend(validate_correction_block(correction))
        problems.extend(validate_correction_edit_coverage(correction, errors_by_sentence.get(correction.sentence_id, [])))
    for feedback in report.canonical_sentence_feedback:
        problems.extend(validate_editorial_self_review(feedback))
    problems.extend(validate_major_upgrade_source_highlights(report))
    problems.extend(validate_chinese_generated_fields(report.model_dump()))
    problems.extend(validate_text_integrity(report.model_dump()))

    if problems:
        joined = "\n".join(f"- {item}" for item in problems[:30])
        extra = "" if len(problems) <= 30 else f"\n- ... {len(problems) - 30} more issue(s)"
        raise ValueError(f"Report quality gate failed:\n{joined}{extra}")


def group_errors_by_sentence(errors: list[CanonicalSentenceError]) -> dict[str, list[CanonicalSentenceError]]:
    grouped: dict[str, list[CanonicalSentenceError]] = {}
    for error in errors:
        grouped.setdefault(error.sentence_id, []).append(error)
    return grouped


def validate_anchor(error: CanonicalSentenceError) -> list[str]:
    problems: list[str] = []
    if error.anchor_status == "sentence_fallback":
        if error.core_issue_key not in SENTENCE_FALLBACK_CORE_ISSUES:
            problems.append(
                f"{error.sentence_id} / {error.error_text!r}: local issue may not use sentence-level fallback"
            )
        if error.render_anchors:
            problems.append(f"{error.sentence_id} / {error.error_text!r}: sentence fallback must not render word anchors")
        return problems

    if error.core_issue_key in LOCAL_ANCHOR_CORE_ISSUES and not error.render_anchors:
        problems.append(f"{error.sentence_id} / {error.error_text!r}: local issue needs a resolved render anchor")
    if is_oversized_anchor(error.sentence_text, error.start, error.end):
        problems.append(
            f"{error.sentence_id} / {error.error_text!r}: resolved anchor is too broad; use a shorter local anchor "
            "or sentence_fallback for a genuine structure-level issue"
        )
    problems.extend(validate_one_anchor(error, error.start, error.end, error.error_text, "primary anchor"))
    for anchor in error.render_anchors:
        if is_oversized_anchor(error.sentence_text, anchor.start, anchor.end):
            problems.append(
                f"{error.sentence_id} / {anchor.text!r}: render anchor is too broad and would over-highlight the essay"
            )
        problems.extend(validate_one_anchor(error, anchor.start, anchor.end, anchor.text, "render anchor"))
    return problems


def is_oversized_anchor(sentence_text: str, start: int, end: int) -> bool:
    span_length = max(0, end - start)
    if not sentence_text or span_length <= 0:
        return False
    ratio = span_length / len(sentence_text)
    word_count = len(re.findall(r"[A-Za-z0-9'-]+", sentence_text[start:end]))
    return ratio >= OVERSIZED_ANCHOR_RATIO or word_count >= OVERSIZED_ANCHOR_WORDS


def validate_one_anchor(error: CanonicalSentenceError, start: int, end: int, anchor_text: str, label: str) -> list[str]:
    problems: list[str] = []
    text = error.sentence_text
    if start > 0 and WORD_CHAR_PATTERN.match(text[start - 1]) and WORD_CHAR_PATTERN.match(text[start]):
        problems.append(anchor_message(error, f"{label} starts inside a word"))
    if end < len(text) and WORD_CHAR_PATTERN.match(text[end - 1]) and WORD_CHAR_PATTERN.match(text[end]):
        problems.append(anchor_message(error, f"{label} ends inside a word"))
    if anchor_text != text[start:end]:
        problems.append(anchor_message(error, f"{label} does not match the sentence slice"))
    return problems


def anchor_message(error: CanonicalSentenceError, reason: str) -> str:
    return f"{error.sentence_id} / {error.error_text!r}: anchor {reason}"


def validate_teacher_note(error: CanonicalSentenceError) -> list[str]:
    problems: list[str] = []
    note = error.teacher_note
    problems.extend(validate_chinese_text(error.error_type_zh, f"{error.sentence_id} / {error.error_text!r}: error_type_zh"))
    texts = [note.summary_zh, *(block.content_zh for block in note.note_blocks)]
    for index, text in enumerate(texts):
        if contains_template_phrase(text):
            problems.append(f"{error.sentence_id} / {error.error_text!r}: teacher note contains template-like wording")
        problems.extend(
            validate_chinese_text(
                text,
                f"{error.sentence_id} / {error.error_text!r}: teacher note {index}",
                allow_short_correction=error.explanation_level == "level_1",
            )
        )

    if error.explanation_level == "level_1":
        if len(note.summary_zh) > 60:
            problems.append(f"{error.sentence_id} / {error.error_text!r}: level_1 summary is too long")
        if note.note_blocks and any(len(block.content_zh) > 70 for block in note.note_blocks):
            problems.append(f"{error.sentence_id} / {error.error_text!r}: level_1 note block is too long")

    normalized_blocks = [normalize_text(block.content_zh) for block in note.note_blocks]
    for index, current in enumerate(normalized_blocks):
        for other in normalized_blocks[index + 1 :]:
            if is_near_duplicate(current, other):
                problems.append(f"{error.sentence_id} / {error.error_text!r}: teacher note has duplicate note blocks")
                return problems
    return problems


def validate_correction_block(correction: CorrectionBlock) -> list[str]:
    problems: list[str] = []
    texts: Iterable[str] = (
        correction.problems_found_zh,
        correction.corrected_sentence_note_zh,
        *correction.suggested_revisions_zh,
        *correction.reasons_zh,
    )
    for text in texts:
        if contains_template_phrase(text):
            problems.append(f"{correction.sentence_id}: correction block contains template-like wording")
        problems.extend(validate_chinese_text(text, f"{correction.sentence_id}: correction block text"))
    if not correction.show_revision_advice and (correction.suggested_revisions or correction.suggested_revisions_zh):
        problems.append(f"{correction.sentence_id}: hidden revision advice still contains suggestions")
    corrected_note = correction.corrected_sentence_note_zh.strip()
    if len(corrected_note) > 90:
        problems.append(f"{correction.sentence_id}: corrected sentence note is too long")
    if corrected_note and is_generic_corrected_sentence_note(corrected_note):
        problems.append(f"{correction.sentence_id}: corrected sentence note is generic and should be omitted")
    fragments = correction.corrected_sentence_fragments
    if fragments and all(fragment.highlighted for fragment in fragments):
        word_count = len(re.findall(r"[A-Za-z0-9'-]+", correction.corrected_sentence))
        if word_count > 6:
            problems.append(f"{correction.sentence_id}: corrected sentence highlights the whole sentence")
    return problems


def validate_correction_edit_coverage(
    correction: CorrectionBlock,
    sentence_errors: list[CanonicalSentenceError],
) -> list[str]:
    """Reject likely hidden corrections.

    The model may merge duplicate labels, but it must not silently fix several
    independent local issues while showing only one narrow issue card.
    """

    problems: list[str] = []
    highlighted = significant_highlighted_correction_fragments(correction)
    if len(highlighted) < 3:
        return problems

    kept_errors = [error for error in sentence_errors if error.is_primary]
    if not kept_errors:
        problems.append(
            f"{correction.sentence_id}: corrected sentence has multiple visible edits but no explained issue"
        )
        return problems

    has_broad_issue = any(error.core_issue_key in BROAD_EDIT_COVERAGE_CORE_ISSUES for error in kept_errors)
    if has_broad_issue and len(kept_errors) == 1:
        issue = kept_errors[0]
        problems.append(
            f"{correction.sentence_id}: corrected sentence changes {len(highlighted)} separate fragments but only "
            f"shows one broad issue ({issue.core_issue_key!r}); add concise local issue cards for independent edits "
            "or reduce the corrected sentence to the explained structure-level change"
        )
        return problems
    elif has_broad_issue:
        return problems

    if len(kept_errors) == 1:
        issue = kept_errors[0]
        problems.append(
            f"{correction.sentence_id}: corrected sentence changes {len(highlighted)} separate fragments "
            f"but only explains one narrow issue ({issue.core_issue_key!r}); add concise issue cards for the other "
            "independent corrections or reduce the corrected sentence to the explained change"
        )
    elif len(highlighted) > len(kept_errors) + 2:
        problems.append(
            f"{correction.sentence_id}: corrected sentence changes {len(highlighted)} fragments but only "
            f"{len(kept_errors)} issues are explained; verify that every independent edit is covered"
        )
    return problems


def significant_highlighted_correction_fragments(correction: CorrectionBlock) -> list[str]:
    fragments: list[str] = []
    for fragment in correction.corrected_sentence_fragments:
        if not fragment.highlighted:
            continue
        normalized = re.sub(r"[^A-Za-z0-9]+", "", fragment.text)
        if len(normalized) >= 3:
            fragments.append(fragment.text.strip())
    return fragments


def validate_major_upgrade_source_highlights(report: ReportModel) -> list[str]:
    problems: list[str] = []
    source_fragment_count = 0
    source_word_count = 0
    paragraphs_with_source = 0

    for paragraph in report.upgrades.major.paragraphs:
        paragraph_has_source = False
        for fragment in paragraph.fragments:
            if not fragment.from_original:
                continue
            source_fragment_count += 1
            paragraph_has_source = True
            source_word_count += len(re.findall(r"[A-Za-z0-9'-]+", fragment.text))
        if paragraph_has_source:
            paragraphs_with_source += 1

    if source_fragment_count == 0:
        problems.append("major upgrade has no from_original fragments; green source highlights would not appear")
    elif source_word_count < 20:
        problems.append(
            f"major upgrade marks only {source_word_count} source-derived words; mark meaningful content derived from the student's original ideas"
        )
    elif paragraphs_with_source < 2:
        problems.append("major upgrade source highlights appear in fewer than two paragraphs")
    return problems


def validate_editorial_self_review(feedback) -> list[str]:
    problems: list[str] = []
    review = feedback.editorial_self_review
    if review.final_decision != "ready":
        problems.append(f"{feedback.sentence_id}: editorial self-review is not ready")
    checks = (
        review.naturalness_check_zh,
        review.redundancy_check_zh,
        review.anchor_check_zh,
        review.teaching_value_check_zh,
    )
    if any(contains_template_phrase(text) for text in checks):
        problems.append(f"{feedback.sentence_id}: editorial self-review contains template-like wording")
    for text in checks:
        problems.extend(validate_chinese_text(text, f"{feedback.sentence_id}: editorial self-review text"))
    if any(len(text.strip()) > 120 for text in checks):
        problems.append(f"{feedback.sentence_id}: editorial self-review check is too long")
    return problems


def validate_chinese_generated_fields(payload) -> list[str]:
    problems: list[str] = []
    for path, value in iter_strings(payload):
        if not is_generated_text_path(path):
            continue
        if not is_chinese_named_field(path):
            continue
        problems.extend(validate_chinese_text(value, path, allow_short_correction=True))
        if len(problems) >= 15:
            break
    return problems


def is_chinese_named_field(path: str) -> bool:
    return (
        path.endswith("_zh")
        or path.endswith(".error_type_zh")
        or path.endswith(".problem_type_zh")
        or ".teacher_note.summary_zh" in path
        or ".note_blocks[" in path and path.endswith(".content_zh")
    )


def validate_chinese_text(value: str, label: str, *, allow_short_correction: bool = False) -> list[str]:
    text = value.strip()
    if not text:
        return []
    problems: list[str] = []
    if contains_english_student_feedback_phrase(text):
        problems.append(f"{label}: contains English template feedback; student-facing zh fields must be Chinese-first")
        return problems

    cjk_count = len(CHINESE_CHAR_PATTERN.findall(text))
    english_word_count = len(ENGLISH_WORD_PATTERN.findall(text))
    if cjk_count == 0 and english_word_count > 0:
        if allow_short_correction and is_short_correction_expression(text):
            return problems
        problems.append(f"{label}: contains English-only feedback in a Chinese field")
    elif english_word_count >= 8 and cjk_count < 4:
        problems.append(f"{label}: English dominates a Chinese student-facing field")
    return problems


def contains_english_student_feedback_phrase(value: str) -> bool:
    lowered = value.casefold()
    return any(phrase.casefold() in lowered for phrase in ENGLISH_STUDENT_FEEDBACK_PHRASES)


def is_short_correction_expression(value: str) -> bool:
    if len(value) > 60:
        return False
    return bool(("->" in value or "→" in value) and ENGLISH_WORD_PATTERN.search(value))


def validate_text_integrity(payload) -> list[str]:
    problems: list[str] = []
    for path, value in iter_strings(payload):
        if not is_generated_text_path(path):
            continue
        if looks_like_corrupt_text(value):
            problems.append(f"{path}: text looks encoding-corrupted or replaced with question marks")
            if len(problems) >= 10:
                break
    return problems


def is_generated_text_path(path: str) -> bool:
    """Avoid rejecting question marks that are part of the student's original essay."""

    if path.startswith("$.essay.paragraphs"):
        return False
    if path.endswith(".sentence_text") or path.endswith(".error_text"):
        return False
    return True


def iter_strings(value, path: str = "$"):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from iter_strings(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from iter_strings(child, f"{path}[{index}]")


def looks_like_corrupt_text(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return False
    if "�" in stripped:
        return True
    if "????" in stripped:
        return True
    if len(stripped) <= 12:
        visible = [char for char in stripped if not char.isspace()]
        if visible and sum(1 for char in visible if char == "?") / len(visible) >= 0.5:
            return True
    return False


def contains_template_phrase(value: str) -> bool:
    return any(phrase in value for phrase in TEMPLATE_PHRASES)


def is_generic_corrected_sentence_note(value: str) -> bool:
    normalized = normalize_text(value)
    return any(normalize_text(phrase) in normalized for phrase in GENERIC_CORRECTED_NOTE_PHRASES)


def normalize_text(value: str) -> str:
    return "".join(ch for ch in value.casefold() if ch.isalnum() or "\u4e00" <= ch <= "\u9fff")


def is_near_duplicate(left: str, right: str) -> bool:
    if not left or not right:
        return False
    shorter, longer = sorted((left, right), key=len)
    if len(shorter) < 12:
        return shorter == longer
    return shorter in longer
