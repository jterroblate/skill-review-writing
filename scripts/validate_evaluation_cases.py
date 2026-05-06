from __future__ import annotations

import json
import sys
from pathlib import Path


REQUIRED_CASE_FIELDS = {"id", "category", "sentence", "expected_behavior_zh", "forbidden_behavior_zh"}
ALLOWED_LEVELS = {"level_1", "level_2", "level_3"}
ALLOWED_CORE_KEYS = {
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
}


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "samples" / "evaluation_cases.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("evaluation_cases.json must contain a non-empty cases list")

    seen: set[str] = set()
    for index, case in enumerate(cases, start=1):
        missing = REQUIRED_CASE_FIELDS - set(case)
        if missing:
            raise ValueError(f"case {index} is missing fields: {sorted(missing)}")
        case_id = case["id"]
        if case_id in seen:
            raise ValueError(f"duplicate case id: {case_id}")
        seen.add(case_id)
        if case.get("expected_level") and case["expected_level"] not in ALLOWED_LEVELS:
            raise ValueError(f"{case_id}: invalid expected_level")
        if case.get("expected_core_issue_key") and case["expected_core_issue_key"] not in ALLOWED_CORE_KEYS:
            raise ValueError(f"{case_id}: invalid expected_core_issue_key")
        if case.get("expected_anchor_text") and case["expected_anchor_text"] not in case["sentence"]:
            raise ValueError(f"{case_id}: expected_anchor_text is not in sentence")
        for related_anchor in case.get("related_anchor_texts", []):
            if related_anchor not in case["sentence"]:
                raise ValueError(f"{case_id}: related anchor {related_anchor!r} is not in sentence")

    print(f"validated {len(cases)} evaluation case(s)")


if __name__ == "__main__":
    main()
