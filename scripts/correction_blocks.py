from __future__ import annotations

from input_models import CorrectionBlock


def normalize_corrections(corrections: list[CorrectionBlock]) -> list[CorrectionBlock]:
    ordered = sorted(corrections, key=lambda item: item.sentence_number)
    for expected, correction in enumerate(ordered, start=1):
        if correction.sentence_number != expected:
            raise ValueError("Correction blocks must be sequential by sentence_number.")
        if correction.correction_id != f"correction-{expected}":
            raise ValueError("Correction block IDs must match sentence_number ordering.")
    return ordered
