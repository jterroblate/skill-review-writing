from __future__ import annotations

import csv
import io
from collections import Counter

from input_models import ErrorCatalogEntry


CATEGORY_LABELS_ZH = {
    "grammar": "语法错误",
    "spelling": "拼写错误",
    "other": "其他问题",
}


def build_error_catalog_csv(error_catalog: list[ErrorCatalogEntry]) -> str:
    frequency = Counter((entry.category_key, entry.error_type_zh, entry.error_type_en) for entry in error_catalog)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(
        [
            "错误大类",
            "错误子类",
            "错误频率",
            "句子编号",
            "错误词/短语",
            "错误描述",
            "错误句子",
        ]
    )
    for entry in error_catalog:
        writer.writerow(
            [
                CATEGORY_LABELS_ZH.get(entry.category_key, entry.category_key),
                entry.error_type_zh,
                frequency[(entry.category_key, entry.error_type_zh, entry.error_type_en)],
                entry.sentence_number,
                entry.error_text,
                entry.error_description_zh,
                entry.sentence_text,
            ]
        )
    return buffer.getvalue()
