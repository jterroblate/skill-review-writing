from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from common import skill_root


CATALOG_PATH = skill_root() / "references" / "task_type_templates.json"


@lru_cache(maxsize=1)
def load_task_type_catalog() -> dict[str, Any]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def get_task_type_definition(task_type_key: str) -> dict[str, Any]:
    task_types = load_task_type_catalog()["task_types"]
    return task_types.get(task_type_key, task_types["undetermined"])


def task_type_exists(task_type_key: str) -> bool:
    return task_type_key in load_task_type_catalog()["task_types"]
