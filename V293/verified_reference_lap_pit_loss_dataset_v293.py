"""Load the pinned 2025 Reference Lap cross-check for 16 game circuits."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_PATH = Path(__file__).with_name("reference_lap_pit_loss_2025_v293.json")
EXPECTED = (
    "Australia", "Chine", "Japon", "Bahreïn", "Imola", "Espagne",
    "Canada", "Autriche", "Silverstone", "Belgique", "Zandvoort",
    "Monza", "États-Unis", "Mexico", "Brazil", "Abu Dhabi",
)


def load_reference_lap_pit_loss_2025_v293() -> dict[str, Any]:
    payload = json.loads(_PATH.read_text(encoding="utf-8"))
    rows = payload.get("records")
    if payload.get("reference_version") != "V293" or payload.get("approved_for_v91") is not False:
        raise ValueError("V293 source must remain a candidate-only reference")
    if not isinstance(rows, list) or tuple(row.get("gp") for row in rows) != EXPECTED:
        raise ValueError("V293 must cover exactly the 16 2025 game circuits in calendar order")
    for row in rows:
        value = row.get("median_pit_lane_loss_excluding_stationary_s")
        if row.get("season_year") != 2025 or not isinstance(value, (int, float)) or value <= 0:
            raise ValueError(f"V293 invalid adjusted candidate for {row.get('gp')}")
        if row.get("stationary_available_count", 0) > row.get("counted_green_stop_count", 0):
            raise ValueError(f"V293 invalid stationary sample count for {row.get('gp')}")
        if not row.get("source_url", "").startswith("https://"):
            raise ValueError(f"V293 missing source URL for {row.get('gp')}")
    return payload


def get_reference_lap_candidate_v293(gp: str) -> dict[str, Any] | None:
    for row in load_reference_lap_pit_loss_2025_v293()["records"]:
        if row["gp"] == gp:
            return dict(row)
    return None


__all__ = ["load_reference_lap_pit_loss_2025_v293", "get_reference_lap_candidate_v293"]
