from __future__ import annotations

import re
from typing import Literal

import bootstrap  # noqa: F401
from pydantic import BaseModel, Field, field_validator, model_validator
from template_guidance import task_type_exists


AnnotationCategory = Literal["spelling", "grammar", "other", "from_original"]
IssueCategory = Literal["spelling", "grammar", "other"]
TaskTypeKey = Literal["opinion", "advantages", "discussion", "phenomenon", "solution", "comparison", "cause", "undetermined"]
CoreIssueKey = Literal[
    "spelling",
    "subject_verb_agreement",
    "verb_form",
    "countability",
    "article_determiner",
    "there_be_misuse",
    "connector_scope",
    "collocation",
    "register",
    "logic_expression",
    "punctuation",
    "word_choice",
    "context_mismatch",
    "style_optimization",
    "argument_support",
    "task_response",
]
ExplanationLevel = Literal["level_1", "level_2", "level_3", "level_4"]
TeacherNoteKind = Literal["rule", "usage", "context", "direction", "warning", "example"]
EditorialDecision = Literal["ready", "revise"]
AnchorStatus = Literal["resolved", "sentence_fallback"]


class RequestModel(BaseModel):
    essay_text: str = Field(min_length=1)
    prompt_text: str | None = None
    essay_title: str | None = None
    student_name: str | None = None
    output_basename: str | None = None

    @field_validator("essay_text")
    @classmethod
    def essay_text_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("essay_text must not be blank")
        return stripped

    @field_validator("output_basename")
    @classmethod
    def validate_output_basename(cls, value: str | None) -> str | None:
        if value is None:
            return value
        stripped = value.strip()
        if not stripped:
            return None
        if not stripped.replace("-", "").replace("_", "").isalnum():
            raise ValueError("output_basename may contain only letters, digits, hyphens, and underscores")
        return stripped


class AnnotationSpan(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    categories: list[AnnotationCategory] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_range(self) -> "AnnotationSpan":
        if self.end <= self.start:
            raise ValueError("annotation end must be greater than start")
        if len(set(self.categories)) != len(self.categories):
            raise ValueError("annotation categories must be unique")
        return self


class RenderAnchorSpan(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    text: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_range(self) -> "RenderAnchorSpan":
        if self.end <= self.start:
            raise ValueError("render anchor end must be greater than start")
        return self


class SentenceRecord(BaseModel):
    sentence_id: str
    correction_id: str
    text: str = Field(min_length=1)
    annotations: list[AnnotationSpan] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_annotations(self) -> "SentenceRecord":
        if not self.sentence_id.startswith("sentence-"):
            raise ValueError("sentence_id must start with 'sentence-'")
        if not self.correction_id.startswith("correction-"):
            raise ValueError("correction_id must start with 'correction-'")
        text_length = len(self.text)
        for annotation in self.annotations:
            if annotation.end > text_length:
                raise ValueError(f"annotation end {annotation.end} exceeds text length {text_length}")
        return self


class ParagraphRecord(BaseModel):
    paragraph_id: str
    sentences: list[SentenceRecord] = Field(min_length=1)


class EssayBody(BaseModel):
    paragraphs: list[ParagraphRecord] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_sentence_ids(self) -> "EssayBody":
        sentence_ids: set[str] = set()
        correction_ids: set[str] = set()
        for paragraph in self.paragraphs:
            for sentence in paragraph.sentences:
                if sentence.sentence_id in sentence_ids:
                    raise ValueError(f"duplicate sentence_id: {sentence.sentence_id}")
                if sentence.correction_id in correction_ids:
                    raise ValueError(f"duplicate correction_id: {sentence.correction_id}")
                sentence_ids.add(sentence.sentence_id)
                correction_ids.add(sentence.correction_id)
        return self


class InitialScore(BaseModel):
    overall_band: float = Field(ge=0, le=9)
    explanation: str = Field(min_length=1)
    explanation_zh: str = Field(min_length=1)

    @field_validator("overall_band")
    @classmethod
    def validate_half_band(cls, value: float) -> float:
        if abs(value * 2 - round(value * 2)) > 1e-9:
            raise ValueError("overall_band must be in 0.5 increments")
        return value


class CorrectionBlock(BaseModel):
    sentence_id: str
    correction_id: str
    sentence_number: int = Field(ge=1)
    problems_found: str = Field(min_length=1)
    problems_found_zh: str = Field(min_length=1)
    show_revision_advice: bool = True
    suggested_revisions: list[str] = Field(default_factory=list)
    suggested_revisions_zh: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    reasons_zh: list[str] = Field(default_factory=list)
    corrected_sentence: str = Field(min_length=1)
    corrected_sentence_note_zh: str = ""
    corrected_sentence_fragments: list["CorrectionTextFragment"] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_bilingual_lengths(self) -> "CorrectionBlock":
        if len(self.suggested_revisions) != len(self.suggested_revisions_zh):
            raise ValueError("suggested_revisions and suggested_revisions_zh must have the same length")
        if len(self.reasons) != len(self.reasons_zh):
            raise ValueError("reasons and reasons_zh must have the same length")
        if not self.show_revision_advice and (self.suggested_revisions or self.suggested_revisions_zh):
            raise ValueError("suggested_revisions must be empty when show_revision_advice is false")
        return self


class CorrectionTextFragment(BaseModel):
    text: str = Field(min_length=1)
    highlighted: bool = False


class ProblemSummaryEntry(BaseModel):
    category_key: IssueCategory
    problem_type_zh: str = Field(min_length=1)
    problem_type_en: str = Field(min_length=1)
    severity_rank: int = Field(ge=1)
    estimated_score_loss_percent: float = Field(gt=0, le=100)
    what_it_is: str = Field(min_length=1)
    why_it_hurts_score: str = Field(min_length=1)
    why_students_make_it: str = Field(min_length=1)
    how_to_avoid: str = Field(min_length=1)


class TeacherNoteBlock(BaseModel):
    kind: TeacherNoteKind
    content_zh: str = Field(min_length=1)


class TeacherNote(BaseModel):
    summary_zh: str = Field(min_length=1)
    note_blocks: list[TeacherNoteBlock] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_density(self) -> "TeacherNote":
        seen: set[tuple[str, str]] = set()
        for block in self.note_blocks:
            marker = (block.kind, block.content_zh.strip())
            if marker in seen:
                raise ValueError("teacher_note.note_blocks must not contain duplicate content")
            seen.add(marker)
        return self


def first_teacher_note_block(teacher_note: TeacherNote, kind: TeacherNoteKind) -> str | None:
    for block in teacher_note.note_blocks:
        if block.kind == kind:
            return block.content_zh
    return None


class AnchorReference(BaseModel):
    anchor_text: str = Field(min_length=1)
    left_context: str | None = None
    right_context: str | None = None
    related_anchor_texts: list[str] = Field(default_factory=list)
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_anchor_range(self) -> "AnchorReference":
        if (self.start is None) != (self.end is None):
            raise ValueError("anchor start and end must be provided together")
        if self.start is not None and self.end is not None and self.end <= self.start:
            raise ValueError("anchor end must be greater than start")
        return self


class SentenceIssueDraft(BaseModel):
    issue_id: str = Field(min_length=1)
    core_issue_key: CoreIssueKey
    explanation_level: ExplanationLevel
    display_category: IssueCategory
    error_type_zh: str = Field(min_length=1)
    error_type_en: str = Field(min_length=1)
    anchor: AnchorReference
    teacher_note: TeacherNote | None = None
    keep: bool = True
    merged_into_issue_id: str | None = None


class EditorialSelfReview(BaseModel):
    naturalness_check_zh: str = Field(min_length=1)
    redundancy_check_zh: str = Field(min_length=1)
    anchor_check_zh: str = Field(min_length=1)
    teaching_value_check_zh: str = Field(min_length=1)
    final_decision: EditorialDecision = "ready"

    @model_validator(mode="after")
    def validate_ready_decision(self) -> "EditorialSelfReview":
        if self.final_decision != "ready":
            raise ValueError("editorial_self_review.final_decision must be 'ready' before rendering")
        return self


class CanonicalSentenceFeedback(BaseModel):
    sentence_id: str
    correction_id: str
    sentence_number: int = Field(ge=1)
    diagnostic_draft: list[SentenceIssueDraft] = Field(default_factory=list)
    teacher_feedback_draft: list[SentenceIssueDraft] = Field(default_factory=list)
    editorial_self_review: EditorialSelfReview
    editorial_review_draft: list[SentenceIssueDraft] = Field(min_length=1)
    problems_found_zh: str = Field(min_length=1)
    show_revision_advice: bool = True
    suggested_revisions_zh: list[str] = Field(default_factory=list)
    corrected_sentence: str = Field(min_length=1)
    corrected_sentence_note_zh: str = ""
    corrected_sentence_fragments: list["CorrectionTextFragment"] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_issue_ids(self) -> "CanonicalSentenceFeedback":
        for collection_name in ("diagnostic_draft", "teacher_feedback_draft", "editorial_review_draft"):
            seen: set[str] = set()
            for issue in getattr(self, collection_name):
                if issue.issue_id in seen:
                    raise ValueError(f"duplicate issue_id '{issue.issue_id}' in {collection_name}")
                seen.add(issue.issue_id)
        review_issue_ids = {issue.issue_id for issue in self.editorial_review_draft}
        for issue in self.editorial_review_draft:
            if issue.merged_into_issue_id and issue.merged_into_issue_id not in review_issue_ids:
                raise ValueError("merged_into_issue_id must reference an issue inside editorial_review_draft")
            if issue.keep and issue.teacher_note is None:
                raise ValueError("kept editorial_review_draft issues must provide teacher_note")
        if not self.show_revision_advice and self.suggested_revisions_zh:
            raise ValueError("suggested_revisions_zh must be empty when show_revision_advice is false")
        return self


class ErrorCatalogEntry(BaseModel):
    category_key: IssueCategory
    core_issue_key: CoreIssueKey
    explanation_level: ExplanationLevel
    error_type_zh: str = Field(min_length=1)
    error_type_en: str = Field(min_length=1)
    sentence_id: str
    sentence_number: int = Field(ge=1)
    sentence_text: str = Field(min_length=1)
    error_text: str = Field(min_length=1)
    error_description: str = Field(min_length=1)
    error_description_zh: str = Field(min_length=1)
    teacher_note: TeacherNote
    rule_explanation_zh: str | None = None
    usage_pattern_zh: str | None = None
    context_mismatch_zh: str | None = None
    better_direction_zh: str | None = None
    location_label: str = Field(min_length=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    anchor_status: AnchorStatus = "resolved"

    @model_validator(mode="after")
    def validate_offsets(self) -> "ErrorCatalogEntry":
        if self.end <= self.start:
            raise ValueError("error catalog end must be greater than start")
        if self.end > len(self.sentence_text):
            raise ValueError("error catalog offsets exceed sentence length")
        exact = self.sentence_text[self.start:self.end]
        if exact != self.error_text:
            raise ValueError(
                f"error_text '{self.error_text}' must match sentence_text slice '{exact}'"
            )
        note_blocks = self.teacher_note.note_blocks
        if self.explanation_level == "level_1":
            if len(note_blocks) > 1:
                raise ValueError("level_1 entries may include at most one short note block")
        elif self.explanation_level == "level_2":
            if len(note_blocks) > 3:
                raise ValueError("level_2 entries may include at most three note blocks")
        else:
            if len(note_blocks) > 5:
                raise ValueError("level_3 entries may include at most five note blocks")
        vague_markers = ("不自然", "直译感", "衔接生硬", "表达不地道")
        if self.explanation_level != "level_1":
            combined = " ".join(
                [self.teacher_note.summary_zh.strip(), *(block.content_zh.strip() for block in note_blocks)]
            ).strip()
            if combined and any(combined == marker for marker in vague_markers):
                raise ValueError("teacher_note must explain the rule, not only a vague judgement")
        if self.core_issue_key == "connector_scope":
            connector_markers = ("however", "but", "therefore", "although", "while", "because", "so", "分号", "层级", "从句", "分句")
            connector_haystack = " ".join(
                [self.teacher_note.summary_zh.strip(), *(block.content_zh.strip() for block in note_blocks)]
            ).lower()
            if not any(marker in connector_haystack for marker in connector_markers):
                raise ValueError("connector_scope explanations must mention connective scope or clause structure")
        return self


class CanonicalSentenceError(BaseModel):
    sentence_id: str
    correction_id: str
    sentence_number: int = Field(ge=1)
    core_issue_key: CoreIssueKey
    explanation_level: ExplanationLevel
    display_category: IssueCategory
    is_primary: bool = True
    error_type_zh: str = Field(min_length=1)
    error_type_en: str = Field(min_length=1)
    sentence_text: str = Field(min_length=1)
    error_text: str = Field(min_length=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    anchor_status: AnchorStatus = "resolved"
    render_anchors: list[RenderAnchorSpan] = Field(default_factory=list)
    teacher_note: TeacherNote
    revision_action_zh: str | None = None

    @property
    def category_key(self) -> IssueCategory:
        return self.display_category

    @property
    def error_description_zh(self) -> str:
        return self.teacher_note.summary_zh

    @property
    def rule_explanation_zh(self) -> str | None:
        return first_teacher_note_block(self.teacher_note, "rule")

    @property
    def usage_pattern_zh(self) -> str | None:
        return first_teacher_note_block(self.teacher_note, "usage")

    @property
    def context_mismatch_zh(self) -> str | None:
        return first_teacher_note_block(self.teacher_note, "context")

    @property
    def better_direction_zh(self) -> str | None:
        return first_teacher_note_block(self.teacher_note, "direction")

    @model_validator(mode="after")
    def validate_offsets(self) -> "CanonicalSentenceError":
        if self.end <= self.start:
            raise ValueError("canonical error end must be greater than start")
        if self.end > len(self.sentence_text):
            raise ValueError("canonical error offsets exceed sentence length")
        exact = self.sentence_text[self.start:self.end]
        if exact != self.error_text:
            raise ValueError(
                f"canonical error_text '{self.error_text}' must match sentence_text slice '{exact}'"
            )
        if self.anchor_status == "sentence_fallback" and self.render_anchors:
            raise ValueError("sentence_fallback errors must not provide word-level render anchors")
        for anchor in self.render_anchors:
            if anchor.end > len(self.sentence_text):
                raise ValueError("render anchor offsets exceed sentence length")
            if self.sentence_text[anchor.start:anchor.end] != anchor.text:
                raise ValueError("render anchor text must match sentence_text slice")
        note_blocks = self.teacher_note.note_blocks
        if self.explanation_level == "level_1":
            if len(note_blocks) > 1:
                raise ValueError("level_1 canonical errors may include at most one note block")
        elif self.explanation_level == "level_2":
            if len(note_blocks) > 3:
                raise ValueError("level_2 canonical errors may include at most three note blocks")
        else:
            if len(note_blocks) > 5:
                raise ValueError("level_3 canonical errors may include at most five note blocks")
        return self


class ChartSlice(BaseModel):
    label_zh: str = Field(min_length=1)
    value: float = Field(gt=0)
    color: str | None = None


class ChartData(BaseModel):
    slices: list[ChartSlice] = Field(min_length=1)


class TemplateParagraphPlan(BaseModel):
    paragraph_id: str
    title_zh: str = Field(min_length=1)
    purpose_zh: str = Field(min_length=1)
    content_points_zh: list[str] = Field(min_length=1)
    sentence_stems_en: list[str] = Field(default_factory=list)
    example_directions_zh: list[str] = Field(default_factory=list)


class PromptTemplatePlan(BaseModel):
    title_zh: str = Field(min_length=1)
    task_form_zh: str = Field(min_length=1)
    task_form_examples_en: list[str] = Field(min_length=1)
    prompt_reframing_zh: str = Field(min_length=1)
    planning_note_zh: str = Field(min_length=1)
    intro_strategy_zh: str = Field(min_length=1)
    body_structure_zh: str = Field(min_length=1)
    concession_strategy_zh: str = Field(min_length=1)
    conclusion_strategy_zh: str = Field(min_length=1)
    thesis_options_zh: list[str] = Field(min_length=1)
    paragraph_plans: list[TemplateParagraphPlan] = Field(min_length=1)
    flexibility_note_zh: str = Field(min_length=1)


class TemplateTreeNode(BaseModel):
    node_id: str
    label_zh: str = Field(min_length=1)
    note_zh: str | None = None
    sample_en: str | None = None
    children: list["TemplateTreeNode"] = Field(default_factory=list)


class TemplateGuidance(BaseModel):
    task_type_key: TaskTypeKey
    task_type_reason_zh: str = Field(min_length=1)
    prompt_focus_zh: str = Field(min_length=1)
    prompt_template: PromptTemplatePlan
    structure_tree: TemplateTreeNode

    @model_validator(mode="after")
    def validate_template_tree(self) -> "TemplateGuidance":
        if not task_type_exists(self.task_type_key):
            raise ValueError(f"unknown task_type_key: {self.task_type_key}")

        seen: set[str] = set()

        def walk(node: TemplateTreeNode) -> None:
            if node.node_id in seen:
                raise ValueError(f"duplicate template tree node_id: {node.node_id}")
            seen.add(node.node_id)
            for child in node.children:
                walk(child)

        walk(self.structure_tree)
        return self


class MinorUpgrade(BaseModel):
    paragraphs: list[str] = Field(min_length=1)


class UpgradeFragment(BaseModel):
    text: str = Field(min_length=1)
    from_original: bool = False


class MajorUpgradeParagraph(BaseModel):
    paragraph_role: Literal["introduction", "body", "conclusion"]
    focus_zh: str = Field(min_length=1)
    fragments: list[UpgradeFragment] = Field(min_length=1)


class MajorUpgrade(BaseModel):
    word_count: int = Field(ge=250)
    target_band_level_zh: str = Field(min_length=1)
    restructure_note_zh: str = Field(min_length=1)
    new_support_added_zh: list[str] = Field(min_length=1)
    paragraphs: list[MajorUpgradeParagraph] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_major_upgrade(self) -> "MajorUpgrade":
        role_counts = {"introduction": 0, "body": 0, "conclusion": 0}
        combined_text_parts: list[str] = []
        for paragraph in self.paragraphs:
            role_counts[paragraph.paragraph_role] += 1
            combined_text_parts.append("".join(fragment.text for fragment in paragraph.fragments))
        if role_counts["introduction"] < 1:
            raise ValueError("major upgrade must include at least one introduction paragraph")
        if role_counts["body"] < 2:
            raise ValueError("major upgrade must include at least two body paragraphs")
        if role_counts["conclusion"] < 1:
            raise ValueError("major upgrade must include at least one conclusion paragraph")

        essay_text = "\n\n".join(combined_text_parts)
        actual_word_count = len(re.findall(r"\b[\w'-]+\b", essay_text))
        if actual_word_count < 250:
            raise ValueError("major upgrade must be at least 250 words")
        if self.word_count != actual_word_count:
            raise ValueError(f"major upgrade word_count must equal actual word count ({actual_word_count})")
        return self


class Upgrades(BaseModel):
    minor: MinorUpgrade
    major: MajorUpgrade


class AuthoringReportModel(BaseModel):
    initial_score: InitialScore
    essay: EssayBody
    problem_summary: list[ProblemSummaryEntry] = Field(min_length=1)
    chart: ChartData
    template_guidance: TemplateGuidance
    upgrades: Upgrades
    canonical_sentence_feedback: list[CanonicalSentenceFeedback] = Field(min_length=1)
    corrections: list[CorrectionBlock] = Field(default_factory=list)
    error_catalog: list[ErrorCatalogEntry] = Field(default_factory=list)
    canonical_errors: list[CanonicalSentenceError] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_feedback_uniqueness(self) -> "AuthoringReportModel":
        sentence_ids = [item.sentence_id for item in self.canonical_sentence_feedback]
        if len(set(sentence_ids)) != len(sentence_ids):
            raise ValueError("canonical_sentence_feedback sentence_id values must be unique")
        return self


class ReportModel(BaseModel):
    initial_score: InitialScore
    essay: EssayBody
    corrections: list[CorrectionBlock] = Field(min_length=1)
    problem_summary: list[ProblemSummaryEntry] = Field(min_length=1)
    error_catalog: list[ErrorCatalogEntry] = Field(min_length=1)
    canonical_errors: list[CanonicalSentenceError] = Field(min_length=1)
    chart: ChartData
    template_guidance: TemplateGuidance
    upgrades: Upgrades
    canonical_sentence_feedback: list[CanonicalSentenceFeedback] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_cross_references(self) -> "ReportModel":
        sentences = flatten_sentences(self.essay)
        by_sentence = {sentence.sentence_id: sentence for sentence in sentences}
        sentence_numbers = {sentence.sentence_id: index for index, sentence in enumerate(sentences, start=1)}
        by_correction = {sentence.correction_id for sentence in sentences}
        correction_numbers = []
        summary_categories = {item.category_key for item in self.problem_summary}
        feedback_sentence_ids = {item.sentence_id for item in self.canonical_sentence_feedback}
        if len(feedback_sentence_ids) != len(self.canonical_sentence_feedback):
            raise ValueError("canonical_sentence_feedback sentence_id values must be unique")

        if feedback_sentence_ids != set(by_sentence):
            raise ValueError("canonical_sentence_feedback must cover every sentence exactly once")
        for feedback in self.canonical_sentence_feedback:
            if feedback.sentence_id not in by_sentence:
                raise ValueError(f"canonical sentence feedback references unknown sentence_id {feedback.sentence_id}")
            sentence = by_sentence[feedback.sentence_id]
            if feedback.correction_id != sentence.correction_id:
                raise ValueError("canonical sentence feedback correction_id must match essay sentence correction_id")
            if feedback.sentence_number != sentence_numbers[feedback.sentence_id]:
                raise ValueError("canonical sentence feedback sentence_number must match essay sentence order")

        for correction in self.corrections:
            if correction.sentence_id not in by_sentence:
                raise ValueError(f"correction references unknown sentence_id {correction.sentence_id}")
            if correction.correction_id not in by_correction:
                raise ValueError(f"correction references unknown correction_id {correction.correction_id}")
            if sentence_numbers[correction.sentence_id] != correction.sentence_number:
                raise ValueError("correction sentence_number must match essay sentence order")
            correction_numbers.append(correction.sentence_number)
        if sorted(correction_numbers) != list(range(1, len(correction_numbers) + 1)):
            raise ValueError("sentence_number values in corrections must be sequential starting at 1")

        annotation_instances = collect_issue_annotations(sentences)
        covered_annotations: set[tuple[str, int, int, str]] = set()
        entries_to_validate = self.canonical_errors or self.error_catalog
        for entry in entries_to_validate:
            if entry.sentence_id not in by_sentence:
                raise ValueError(f"error entry references unknown sentence_id {entry.sentence_id}")
            if sentence_numbers[entry.sentence_id] != entry.sentence_number:
                raise ValueError("error entry sentence_number must match essay sentence order")
            sentence = by_sentence[entry.sentence_id]
            if sentence.text != entry.sentence_text:
                raise ValueError("error entry sentence_text must match essay sentence text")
            if entry.category_key not in summary_categories:
                raise ValueError(f"error entry category '{entry.category_key}' is missing from problem_summary")
            if entry.anchor_status == "sentence_fallback":
                continue
            matched = False
            for annotation in sentence.annotations:
                overlapping = not (entry.end <= annotation.start or entry.start >= annotation.end)
                if not overlapping:
                    continue
                category_matches = entry.category_key in annotation.categories
                merged_cross_category = (
                    entry.core_issue_key in {"countability", "there_be_misuse", "connector_scope", "word_choice", "register"}
                    and any(category in annotation.categories for category in {"grammar", "other"})
                )
                if not category_matches and not merged_cross_category:
                    continue
                for category in annotation.categories:
                    if category in {"spelling", "grammar", "other"}:
                        covered_annotations.add((entry.sentence_id, annotation.start, annotation.end, category))
                matched = True
            if not matched:
                raise ValueError(
                    f"error entry for {entry.sentence_id} {entry.start}-{entry.end} does not overlap a matching annotation"
                )

        if annotation_instances:
            coverage_ratio = len(covered_annotations) / len(annotation_instances)
            if coverage_ratio < 0.8:
                raise ValueError(
                    f"error catalog covers only {coverage_ratio:.0%} of annotated issue instances; at least 80% is required"
                )

        if self.canonical_errors:
            if len(self.canonical_errors) != len(self.error_catalog):
                raise ValueError("canonical_errors and error_catalog must contain the same number of entries")
            for canonical, catalog in zip(
                sorted(self.canonical_errors, key=lambda item: (item.sentence_number, item.start, item.end, item.core_issue_key)),
                sorted(self.error_catalog, key=lambda item: (item.sentence_number, item.start, item.end, item.core_issue_key)),
            ):
                comparable = (
                    canonical.sentence_id == catalog.sentence_id
                    and canonical.start == catalog.start
                    and canonical.end == catalog.end
                    and canonical.core_issue_key == catalog.core_issue_key
                    and canonical.display_category == catalog.category_key
                    and canonical.anchor_status == catalog.anchor_status
                )
                if not comparable:
                    raise ValueError("canonical_errors and error_catalog must stay aligned after projection")

        feedback_by_sentence = {item.sentence_id: item for item in self.canonical_sentence_feedback}
        for correction in self.corrections:
            feedback = feedback_by_sentence.get(correction.sentence_id)
            if not feedback:
                raise ValueError("each correction must have matching canonical_sentence_feedback")
            if correction.problems_found_zh != feedback.problems_found_zh:
                raise ValueError("corrections must be projected from canonical_sentence_feedback problems_found_zh")
            if correction.show_revision_advice != feedback.show_revision_advice:
                raise ValueError("corrections must be projected from canonical_sentence_feedback show_revision_advice")
            if correction.suggested_revisions_zh != feedback.suggested_revisions_zh:
                raise ValueError("corrections must be projected from canonical_sentence_feedback suggested_revisions_zh")
            if correction.corrected_sentence != feedback.corrected_sentence:
                raise ValueError("corrections must be projected from canonical_sentence_feedback corrected_sentence")
            if correction.corrected_sentence_note_zh != feedback.corrected_sentence_note_zh:
                raise ValueError("corrections must be projected from canonical_sentence_feedback corrected_sentence_note_zh")

        by_sentence_entries: dict[str, list[CanonicalSentenceError | ErrorCatalogEntry]] = {}
        for entry in entries_to_validate:
            by_sentence_entries.setdefault(entry.sentence_id, []).append(entry)
        mergeable_families = {
            frozenset({"countability", "collocation"}): "countability",
            frozenset({"there_be_misuse", "word_choice"}): "there_be_misuse",
            frozenset({"there_be_misuse", "collocation"}): "there_be_misuse",
            frozenset({"there_be_misuse", "logic_expression"}): "there_be_misuse",
            frozenset({"connector_scope", "logic_expression"}): "connector_scope",
            frozenset({"connector_scope", "punctuation"}): "connector_scope",
            frozenset({"word_choice", "register"}): "word_choice",
            frozenset({"subject_verb_agreement", "verb_form"}): "subject_verb_agreement",
        }
        for sentence_id, entries in by_sentence_entries.items():
            for index, left in enumerate(entries):
                for right in entries[index + 1:]:
                    if left.end <= right.start or left.start >= right.end:
                        continue
                    if left.core_issue_key == right.core_issue_key:
                        raise ValueError(
                            f"sentence {sentence_id} contains duplicate overlapping error entries for core_issue_key '{left.core_issue_key}'"
                        )
                    family_key = frozenset({left.core_issue_key, right.core_issue_key})
                    if family_key in mergeable_families:
                        raise ValueError(
                            f"sentence {sentence_id} contains overlapping error entries that should have been consolidated into '{mergeable_families[family_key]}'"
                        )

        sentence_entry_map = by_sentence_entries
        for correction in self.corrections:
            sentence_entries = sentence_entry_map.get(correction.sentence_id, [])
            if sentence_entries:
                error_descriptions = {
                    normalize_comparison_text(entry.error_description_zh) for entry in sentence_entries
                }
                if normalize_comparison_text(correction.problems_found_zh) in error_descriptions:
                    raise ValueError("problems_found_zh must not simply repeat an error_description_zh")
        return self


def flatten_sentences(essay: EssayBody) -> list[SentenceRecord]:
    return [sentence for paragraph in essay.paragraphs for sentence in paragraph.sentences]


def collect_issue_annotations(sentences: list[SentenceRecord]) -> set[tuple[str, int, int, str]]:
    instances: set[tuple[str, int, int, str]] = set()
    for sentence in sentences:
        for annotation in sentence.annotations:
            for category in annotation.categories:
                if category in {"spelling", "grammar", "other"}:
                    instances.add((sentence.sentence_id, annotation.start, annotation.end, category))
    return instances


def normalize_comparison_text(value: str) -> str:
    return re.sub(r"[\W_]+", "", value.casefold())
