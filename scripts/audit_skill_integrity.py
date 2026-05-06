from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


PLUGIN_NAME = "skill-review-writing"
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".ps1"}
LEGACY_RENDERER_PATTERN = re.compile(r"(html|pdf)_renderer_v\d+\.py$")
MOJIBAKE_MARKERS = (
    "Ã",
    "Â",
    "â€",
    "â€œ",
    "â€\x9d",
    "â†’",
    "åŽ",
    "æ–",
    "æ‰",
    "çº",
)
REQUIRED_FILES = (
    ".codex-plugin/plugin.json",
    "skills/skill-review-writing/SKILL.md",
    "skills/skill-review-writing/references/analysis_contract.md",
    "skills/skill-review-writing/references/report_rules.md",
    "skills/skill-review-writing/scripts/guidelines/correction_quality_guidelines.md",
    "skills/skill-review-writing/scripts/editorial_consolidation.py",
    "skills/skill-review-writing/scripts/quality_gate.py",
    "skills/skill-review-writing/scripts/html_renderer.py",
    "skills/skill-review-writing/scripts/pdf_renderer.py",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit IELTS writing skill package integrity before sync/release.")
    parser.add_argument(
        "--plugin-root",
        default=str(Path(__file__).resolve().parents[3]),
        help="Path to plugins/skill-review-writing",
    )
    parser.add_argument(
        "--allow-runtime",
        action="store_true",
        help="Allow installed runtime directories such as .deps. Use this for active Codex cache checks.",
    )
    return parser.parse_args()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    plugin_root = Path(args.plugin_root).resolve()
    problems: list[str] = []

    if plugin_root.name != PLUGIN_NAME and not (plugin_root / "skills" / PLUGIN_NAME).exists():
        problems.append(f"plugin root should end with {PLUGIN_NAME!r} or contain skills/{PLUGIN_NAME}: {plugin_root}")
    problems.extend(check_required_files(plugin_root))
    if not args.allow_runtime:
        problems.extend(check_no_runtime_dirs(plugin_root))
    problems.extend(check_no_legacy_renderers(plugin_root))
    problems.extend(check_text_integrity(plugin_root))
    problems.extend(check_guidance_references(plugin_root))

    if problems:
        print("Skill integrity audit failed:")
        for problem in problems:
            print(f"- {problem}")
        raise SystemExit(1)

    print(f"Skill integrity audit passed: {plugin_root}")


def check_required_files(plugin_root: Path) -> list[str]:
    problems: list[str] = []
    for relative in REQUIRED_FILES:
        if not (plugin_root / relative).exists():
            problems.append(f"missing required file: {relative}")
    return problems


def check_no_runtime_dirs(plugin_root: Path) -> list[str]:
    problems: list[str] = []
    for relative in ("skills/skill-review-writing/.deps", "skills/skill-review-writing/outputs"):
        if (plugin_root / relative).exists():
            problems.append(f"runtime directory should not be packaged: {relative}")
    return problems


def check_no_legacy_renderers(plugin_root: Path) -> list[str]:
    problems: list[str] = []
    scripts_dir = plugin_root / "skills" / PLUGIN_NAME / "scripts"
    for file in scripts_dir.glob("*.py"):
        if LEGACY_RENDERER_PATTERN.match(file.name):
            problems.append(f"legacy renderer remains: {file.relative_to(plugin_root)}")
    return problems


def check_text_integrity(plugin_root: Path) -> list[str]:
    problems: list[str] = []
    self_path = Path(__file__).resolve()
    for file in plugin_root.rglob("*"):
        if file.is_dir() or file.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if file.resolve() == self_path:
            continue
        if any(part in {".deps", "outputs", "__pycache__"} for part in file.parts):
            continue
        try:
            text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            problems.append(f"{file.relative_to(plugin_root)} is not valid UTF-8: {exc}")
            continue
        for marker in MOJIBAKE_MARKERS:
            if marker in text:
                problems.append(f"{file.relative_to(plugin_root)} contains suspicious replacement text: {marker!r}")
                break
    return problems


def check_guidance_references(plugin_root: Path) -> list[str]:
    skill = read_text(plugin_root / "skills" / PLUGIN_NAME / "SKILL.md")
    contract = read_text(plugin_root / "skills" / PLUGIN_NAME / "references" / "analysis_contract.md")
    reference_path = "scripts/guidelines/correction_quality_guidelines.md"
    problems: list[str] = []
    if reference_path not in skill:
        problems.append("SKILL.md does not require the correction quality guidance file")
    if reference_path not in contract:
        problems.append("analysis_contract.md does not describe the correction quality guidance file")
    if "canonical_sentence_feedback" not in skill:
        problems.append("SKILL.md does not name canonical_sentence_feedback as the correction source of truth")
    return problems


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


if __name__ == "__main__":
    main()
