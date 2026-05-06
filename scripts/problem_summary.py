from __future__ import annotations

from input_models import ChartSlice, ProblemSummaryEntry


DEFAULT_COLORS = ["#58727D", "#9A7A64", "#7C9185", "#B7A48B", "#8896A5"]


def normalize_problem_summary(problem_summary: list[ProblemSummaryEntry]) -> list[ProblemSummaryEntry]:
    ordered = sorted(problem_summary, key=lambda item: item.severity_rank)
    for expected, item in enumerate(ordered, start=1):
        if item.severity_rank != expected:
            raise ValueError("Problem summary entries must use sequential severity_rank values.")
    return ordered


def normalize_chart_slices(chart_slices: list[ChartSlice]) -> list[ChartSlice]:
    total = sum(slice_.value for slice_ in chart_slices)
    if total <= 0:
        raise ValueError("Chart slice total must be greater than zero.")
    normalized: list[ChartSlice] = []
    for index, slice_ in enumerate(chart_slices):
        normalized.append(
            ChartSlice(
                label_zh=slice_.label_zh,
                value=(slice_.value / total) * 100,
                color=slice_.color or DEFAULT_COLORS[index % len(DEFAULT_COLORS)],
            )
        )
    return normalized
