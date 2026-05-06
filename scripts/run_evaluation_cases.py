from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import bootstrap  # noqa: F401
from common import read_json
from editorial_consolidation import consolidate_report_payload
from input_models import AuthoringReportModel, ReportModel
from quality_gate import TEMPLATE_PHRASES, validate_report_quality


@dataclass
class CaseResult:
    case_id: str
    status: str
    details: list[str]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run fixed IELTS correction evaluation cases against a report_data.json file.")
    parser.add_argument("--report-data", required=True, help="Path to report_data.json generated for one or more evaluation cases")
    parser.add_argument(
        "--cases",
        default=str(Path(__file__).resolve().parents[1] / "samples" / "evaluation_cases.json"),
        help="Path to evaluation_cases.json",
    )
    parser.add_argument(
        "--allow-all-skipped",
        action="store_true",
        help="Allow a report that does not cover any fixed evaluation case to exit successfully.",
    )
    parser.add_argument(
        "--min-covered",
        type=int,
        default=1,
        help="Minimum number of non-skipped cases required for success. Defaults to 1.",
    )
    return parser.parse_args()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    cases = json.loads(Path(args.cases).read_text(encoding="utf-8-sig"))["cases"]
    raw_report = read_json(Path(args.report_data).resolve())
    authoring_report = AuthoringReportModel.model_validate(raw_report)
    report = ReportModel.model_validate(consolidate_report_payload(authoring_report.model_dump()))
    validate_report_quality(report)

    results = [evaluate_case(case, report) for case in cases]
    passed = sum(1 for result in results if result.status == "PASS")
    skipped = sum(1 for result in results if result.status == "SKIP")
    failed = sum(1 for result in results if result.status == "FAIL")

    for result in results:
        if result.status == "PASS":
            print(f"PASS {result.case_id}")
        elif result.status == "SKIP":
            print(f"SKIP {result.case_id}: {'; '.join(result.details)}")
        else:
            print(f"FAIL {result.case_id}: {'; '.join(result.details)}")

    print(f"summary: {passed} passed, {failed} failed, {skipped} skipped")
    covered = passed + failed
    if covered < args.min_covered:
        print(f"FAIL coverage: only {covered} covered case(s), expected at least {args.min_covered}")
        raise SystemExit(1)
    if not args.allow_all_skipped and covered == 0:
        print("FAIL coverage: all evaluation cases were skipped")
        raise SystemExit(1)
    if failed:
        raise SystemExit(1)


def evaluate_case(case: dict, report: ReportModel) -> CaseResult:
    sentence = find_sentence(case["sentence"], report)
    if sentence is None:
        return CaseResult(case["id"], "SKIP", ["sentence not present in this report"])

    errors = [error for error in report.canonical_errors if error.sentence_id == sentence.sentence_id]
    details: list[str] = []

    expected_key = case.get("expected_core_issue_key")
    if expected_key and not any(error.core_issue_key == expected_key for error in errors):
        details.append(f"missing core_issue_key {expected_key}")

    expected_level = case.get("expected_level")
    if expected_level:
        matching = [error for error in errors if not expected_key or error.core_issue_key == expected_key]
        if matching and not any(error.explanation_level == expected_level for error in matching):
            actual = ", ".join(sorted({error.explanation_level for error in matching}))
            details.append(f"expected level {expected_level}, got {actual}")

    expected_anchor = case.get("expected_anchor_text")
    if expected_anchor and not any(anchor_text_present(error, expected_anchor) for error in errors):
        details.append(f"missing anchor {expected_anchor!r}")

    for related_anchor in case.get("related_anchor_texts", []):
        if not any(anchor_text_present(error, related_anchor) for error in errors):
            details.append(f"missing related anchor {related_anchor!r}")

    student_facing_text = collect_student_facing_text(sentence.sentence_id, report)
    for phrase in TEMPLATE_PHRASES:
        if phrase in student_facing_text:
            details.append(f"template phrase leaked: {phrase}")
            break

    for error in errors:
        if error.explanation_level == "level_1" and len(error.teacher_note.summary_zh) > 60:
            details.append(f"level_1 summary too long for {error.error_text!r}")

    return CaseResult(case["id"], "FAIL" if details else "PASS", details)


def find_sentence(text: str, report: ReportModel):
    normalized = normalize_space(text)
    for paragraph in report.essay.paragraphs:
        for sentence in paragraph.sentences:
            if normalize_space(sentence.text) == normalized:
                return sentence
    return None


def anchor_text_present(error, expected_text: str) -> bool:
    if error.error_text == expected_text:
        return True
    return any(anchor.text == expected_text for anchor in error.render_anchors)


def collect_student_facing_text(sentence_id: str, report: ReportModel) -> str:
    parts: list[str] = []
    for error in report.canonical_errors:
        if error.sentence_id != sentence_id:
            continue
        parts.append(error.teacher_note.summary_zh)
        parts.extend(block.content_zh for block in error.teacher_note.note_blocks)
    for correction in report.corrections:
        if correction.sentence_id == sentence_id:
            parts.append(correction.problems_found_zh)
            parts.extend(correction.suggested_revisions_zh)
            parts.append(correction.corrected_sentence_note_zh)
    return "\n".join(parts)


def normalize_space(value: str) -> str:
    return " ".join(value.split())


if __name__ == "__main__":
    main()
