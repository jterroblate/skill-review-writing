#!/usr/bin/env python3
"""
Reusable report_data.json generator for IELTS Writing Review.

This script generates a Pydantic-validated report_data.json from:
  - request.json (contains essay_text, prompt_text, etc.)
  - Per-sentence correction data defined in build_report_data()

Usage:
  python3 scripts/generate_report_data.py \\
    --input skills/skill-review-writing/inputs/request.json \\
    --output skills/skill-review-writing/inputs/report_data.json

Then run:
  python3 scripts/process_essay.py --input skills/skill-review-writing/inputs/request.json
"""

import argparse, json, re as _re
from typing import Any


# =============================================================
# HELPER: Build sentence list from essay
# =============================================================

def split_sentences(text: str) -> list[str]:
    """Split essay text into individual sentences.
    
    ⚠️ Each sentence MUST end with a period / ! / ?.
    If two clauses are joined by a comma, they count as one sentence.
    """
    return [p.strip() for p in _re.split(r'(?<=[.!?])\s+', text) if p.strip()]


def segment_paragraphs(paragraph_texts: list[str]) -> list[tuple[str, str, str, int, int]]:
    """Build (sentence_id, correction_id, text, para_idx, sent_in_para) from paragraphs."""
    result = []
    n = 0
    for pi, pt in enumerate(paragraph_texts):
        sents = split_sentences(pt)
        for si, st in enumerate(sents):
            n += 1
            result.append((f"sentence-{n}", f"correction-{n}", st, pi, si))
    return result


# =============================================================
# HELPER: Build annotation spans from known errors
# =============================================================

def find_annotations(text: str) -> list[dict]:
    """Find spelling/grammar error offsets in a sentence."""
    targets = [
        # Add common misspellings here
        ("socity", ["spelling"]), ("goverment", ["spelling"]),
        ("pullution", ["spelling"]), ("bulid", ["spelling"]),
        ("convinient", ["spelling"]), ("enviroment", ["spelling"]),
        # ... add more as needed
    ]
    anns = []
    tl = text.lower()
    for pat, cats in targets:
        idx = tl.find(pat)
        if idx >= 0:
            anns.append({"start": idx, "end": idx + len(pat), "categories": list(cats)})
    # Deduplicate
    anns.sort(key=lambda x: (x["start"], -x["end"]))
    result = []
    for a in anns:
        if result and result[-1]["start"] <= a["start"] and result[-1]["end"] >= a["end"]:
            result[-1]["categories"] = list(set(result[-1]["categories"] + a["categories"]))
        else:
            result.append(a)
    return result


# =============================================================
# HELPER FACTORIES
# =============================================================

def iss(issue_id: str, core_key: str, level: str, category: str,
        zh: str, en: str, anchor_text: str,
        left: str = "", right: str = "", related: list[str] | None = None,
        summary_zh: str = "", blocks: list[dict] | None = None) -> dict:
    """Create a SentenceIssueDraft-compatible dict."""
    return {
        "issue_id": issue_id,
        "core_issue_key": core_key,
        "explanation_level": level,
        "display_category": category,
        "error_type_zh": zh,
        "error_type_en": en,
        "anchor": {
            "anchor_text": anchor_text,
            "left_context": left,
            "right_context": right,
            "related_anchor_texts": related or [],
        },
        "teacher_note": {
            "summary_zh": summary_zh,
            "note_blocks": blocks or [],
        },
    }


def nb(kind: str, content: str) -> dict:
    """Create a TeacherNoteBlock.
    
    kind must be one of: rule, usage, context, direction, warning, example
    content_zh MUST contain Chinese characters (quality gate check).
    """
    return {"kind": kind, "content_zh": content}


def review(natural: str, redundancy: str, anchor: str, teaching: str) -> dict:
    """Create an EditorialSelfReview with final_decision='ready'."""
    return {
        "naturalness_check_zh": natural,
        "redundancy_check_zh": redundancy,
        "anchor_check_zh": anchor,
        "teaching_value_check_zh": teaching,
        "final_decision": "ready",
    }


def sf(sid: str, cid: str, snum: int,
       diag: list[dict], teacher: list[dict] | None,
       self_review: dict, editorial: list[dict] | None,
       problems: str, corrected: str,
       suggestions: list[str], fragments: list[tuple[str, bool]],
       note: str = "") -> dict:
    """Create a CanonicalSentenceFeedback-compatible dict.
    
    - If teacher is None/empty, uses diag as fallback.
    - If editorial is None/empty, uses diag as fallback (ensures min_length=1).
    - All content_zh fields MUST contain Chinese characters.
    """
    t = teacher if teacher else diag
    e = editorial if editorial else diag
    return {
        "sentence_id": sid,
        "correction_id": cid,
        "sentence_number": snum,
        "diagnostic_draft": diag,
        "teacher_feedback_draft": t,
        "editorial_self_review": self_review,
        "editorial_review_draft": e,
        "problems_found_zh": problems,
        "show_revision_advice": True,
        "suggested_revisions_zh": suggestions,
        "corrected_sentence": corrected,
        "corrected_sentence_note_zh": note,
        "corrected_sentence_fragments": [
            {"text": t, "highlighted": h} for t, h in fragments
        ],
    }


def frag(text: str, highlighted: bool = False) -> tuple[str, bool]:
    """Create a (text, highlighted) tuple for sf()."""
    return (text, highlighted)


# =============================================================
# MAIN DATA BUILDER — Override this for each essay
# =============================================================

def build_report_data(paragraph_texts: list[str]) -> dict:
    """Build the complete report dict matching AuthoringReportModel.
    
    Override this function for each essay with proper per-sentence feedback.
    """

    sent_list = segment_paragraphs(paragraph_texts)
    sent_count = len(sent_list)

    # Build essay body
    para_groups: dict[int, list] = {}
    for sid, cid, text, pi, si in sent_list:
        para_groups.setdefault(pi, []).append((sid, cid, text, si))

    paragraphs = []
    for pi in sorted(para_groups.keys()):
        sents = para_groups[pi]
        sentence_list = [{
            "sentence_id": sid,
            "correction_id": cid,
            "text": text,
            "annotations": find_annotations(text),
        } for sid, cid, text, si in sorted(sents, key=lambda x: x[3])]
        paragraphs.append({"paragraph_id": f"p{pi+1}", "sentences": sentence_list})

    # =============================================================
    # PER-SENTENCE FEEDBACK — Build one sf() call per sentence
    # =============================================================
    #
    # Example feedback for a single sentence:
    #
    # d["sentence-1"] = sf("sentence-1", "correction-1", 1,
    #     diag=[
    #         iss("iss-1-1", "spelling", "level_1", "spelling",
    #             "拼写错误", "Spelling Error", "socity",
    #             left="In modern ", right=", more and",
    #             summary_zh="socity 拼写错误，正确是 society",
    #             blocks=[nb("rule", "society 的正确拼写是 s-o-c-i-e-t-y")]),
    #     ],
    #     teacher=None,  # auto-falls back to diag
    #     self_review=review("简短指出", "单问题", "完整词", "level_1 匹配"),
    #     editorial=None,  # auto-falls back to diag
    #     problems="socity 拼写错误",
    #     corrected="In modern society, ...",
    #     suggestions=["socity 改为 society"],
    #     fragments=[
    #         frag("In modern "), frag("society", True), frag("..."),
    #     ],
    # )
    #
    # ⚠️ CRITICAL RULES ⚠️
    # 1. All content_zh / summary_zh MUST have Chinese characters
    # 2. All anchor_text MUST be a substring of the original sentence text
    # 3. editorial_review_draft must have ≥1 item per sentence
    # 4. Each highlighted fragment should be explainable by an issue
    # 5. core_issue_key must be one of the valid Literal values:
    #    spelling, subject_verb_agreement, verb_form, countability,
    #    article_determiner, there_be_misuse, connector_scope,
    #    collocation, register, logic_expression, punctuation,
    #    word_choice, context_mismatch, style_optimization,
    #    argument_support, task_response
    #    (NOT gerund_subject, NOT sentence_structure)
    #

    # ⚡ GENERATE PER-SENTENCE FEEDBACK HERE  ⚡
    canonical_feedback = []

    return {
        "initial_score": {
            "overall_band": 4.5,
            "explanation": "...",
            "explanation_zh": "...",
        },
        "essay": {"paragraphs": paragraphs},
        "problem_summary": [
            {
                "category_key": "spelling",
                "problem_type_zh": "拼写错误",
                "problem_type_en": "Spelling Errors",
                "severity_rank": 1,
                "estimated_score_loss_percent": 30.0,
                "what_it_is": "...",
                "why_it_hurts_score": "...",
                "why_students_make_it": "...",
                "how_to_avoid": "...",
            },
        ],
        "chart": {
            "slices": [
                {"label_zh": "语法", "value": 40.0, "color": "#DA8A67"},
                {"label_zh": "表达/逻辑", "value": 33.0, "color": "#80B8D8"},
                {"label_zh": "拼写", "value": 27.0, "color": "#E1C47C"},
            ]
        },
        "template_guidance": {
            "task_type_key": "solution",
            "task_type_reason_zh": "...",
            "prompt_focus_zh": "...",
            "prompt_template": {
                "title_zh": "...",
                "task_form_zh": "...",
                "task_form_examples_en": ["..."],
                "prompt_reframing_zh": "...",
                "planning_note_zh": "...",
                "intro_strategy_zh": "...",
                "body_structure_zh": "...",
                "concession_strategy_zh": "...",
                "conclusion_strategy_zh": "...",
                "thesis_options_zh": ["..."],  # ✅ list[str]
                "paragraph_plans": [
                    {
                        "paragraph_id": "body1",
                        "title_zh": "...",
                        "purpose_zh": "...",
                        "content_points_zh": ["..."],  # ✅ list[str]
                        "sentence_stems_en": ["..."],
                        "example_directions_zh": ["..."],  # ✅ list[str]
                    },
                ],
                "flexibility_note_zh": "...",
            },
            "structure_tree": {
                "node_id": "root",  # NOT "skeleton"
                "label_zh": "...",
                "note_zh": "...",
                "sample_en": "",
                "children": [
                    {
                        "node_id": "intro",
                        "label_zh": "...",
                        "note_zh": "...",
                        "sample_en": "...",
                        "children": [],
                    },
                ],
            },
        },
        "upgrades": {
            "minor": {
                "paragraphs": [
                    "全文修正版本字符串",  # ✅ list[str], not list[dict]
                ],
            },
            "major": {
                "word_count": 0,  # ⚠️ must match actual word count
                "target_band_level_zh": "目标 Band 6.5-7.0",
                "restructure_note_zh": "...",
                "new_support_added_zh": ["..."],  # ✅ list[str]
                "paragraphs": [
                    {
                        "paragraph_role": "introduction",  # only: introduction / body / conclusion
                        "focus_zh": "...",
                        "fragments": [
                            {"text": "...", "from_original": True},
                        ],
                    },
                ],
            },
        },
        "canonical_sentence_feedback": canonical_feedback,
    }


# =============================================================
# CLI
# =============================================================

def main():
    parser = argparse.ArgumentParser(description="Generate report_data.json")
    parser.add_argument("--input", required=True, help="Path to request.json")
    parser.add_argument("--output", required=True, help="Output path for report_data.json")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        request = json.load(f)

    # Split essay into paragraphs (by double newline)
    raw_paragraphs = [p.strip() for p in request["essay_text"].split("\n\n") if p.strip()]

    report = build_report_data(raw_paragraphs)

    # Update word count in major upgrade
    total_words = sum(
        len("".join(f["text"] for f in para["fragments"]).split())
        for para in report["upgrades"]["major"]["paragraphs"]
    )
    report["upgrades"]["major"]["word_count"] = total_words

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Written {args.output} ({len(json.dumps(report, ensure_ascii=False, indent=2))} bytes)")


if __name__ == "__main__":
    main()
