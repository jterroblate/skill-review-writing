from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import now_run_id, read_json, skill_root, write_json
from editorial_consolidation import consolidate_report_payload
from export_writer import build_error_catalog_csv
from html_renderer import render_html_report
from input_models import AuthoringReportModel, ReportModel, RequestModel
from pdf_renderer import render_pdf_report
from quality_gate import validate_report_quality
from sentence_segmentation import infer_basename


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render IELTS writing correction reports from request.json and report_data.json.")
    parser.add_argument("--input", required=True, help="Path to request.json")
    parser.add_argument("--report-data", help="Optional path to report_data.json")
    parser.add_argument("--output-root", default=str(skill_root() / "outputs"), help="Directory used to store generated report folders")
    return parser.parse_args()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    request_path = Path(args.input).resolve()
    request = RequestModel.model_validate(read_json(request_path))

    report_path = Path(args.report_data).resolve() if args.report_data else request_path.with_name("report_data.json")
    if not report_path.exists():
        raise FileNotFoundError(
            f"report_data.json not found at {report_path}. The $skill-review-writing skill must create report_data.json before rendering."
        )
    raw_report = read_json(report_path)
    authoring_report = AuthoringReportModel.model_validate(raw_report)
    consolidated_report = consolidate_report_payload(authoring_report.model_dump())
    report = ReportModel.model_validate(consolidated_report)
    validate_report_quality(report)

    basename = infer_basename(request)
    output_root = Path(args.output_root).resolve()
    output_dir = output_root / f"{basename}__{now_run_id()}"
    output_dir.mkdir(parents=True, exist_ok=True)

    html_path = output_dir / f"{basename}_correction_report.html"
    pdf_path = output_dir / f"{basename}_correction_report.pdf"
    csv_path = output_dir / f"{basename}_error_catalog.csv"

    write_json(output_dir / "request.json", request.model_dump())
    write_json(output_dir / "report_data.json", report.model_dump())

    template_path = skill_root() / "templates" / "report_shell.html"
    html_path.write_text(render_html_report(request, report, template_path), encoding="utf-8")
    render_pdf_report(request, report, pdf_path)
    csv_path.write_text(build_error_catalog_csv(report.error_catalog), encoding="utf-8-sig")

    print(output_dir)
    print(html_path)
    print(pdf_path)
    print(csv_path)


if __name__ == "__main__":
    main()
