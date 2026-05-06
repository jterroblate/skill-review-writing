from __future__ import annotations

import re

from common import slugify
from input_models import RequestModel


SENTENCE_BOUNDARY_RE = re.compile(r"(?<=[.!?])(?:[\"')\]]+)?\s+(?=[A-Z0-9\"'])")


def split_paragraphs(essay_text: str) -> list[str]:
    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n+", essay_text.strip()) if paragraph.strip()]
    return paragraphs or [essay_text.strip()]


def split_sentences(paragraph_text: str) -> list[str]:
    parts = [part.strip() for part in SENTENCE_BOUNDARY_RE.split(paragraph_text.strip()) if part.strip()]
    return parts or [paragraph_text.strip()]


def infer_basename(request: RequestModel) -> str:
    if request.output_basename:
        return slugify(request.output_basename)
    if request.essay_title:
        return slugify(request.essay_title)
    first_words = " ".join(request.essay_text.split()[:8])
    return slugify(first_words or "essay")
