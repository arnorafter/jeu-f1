"""Load the pinned gross-only German pit-loss evidence from V292."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_PATH = Path(__file__).with_name("historical_gross_only_pit_loss_v292.json")
EXPECTED = ("Hockenheim", "Nürburgring")


def load_historical_gross_only_pit_loss_v292() -> dict[str, Any]:
    payload = json.loads(_PATH.read_text(encoding="utf-8"))
    rows = payload.get("records")
    if payload.get("reference_version") != "V292" or payload.get("approved_for_v91") is not False:
        raise ValueError("V292 historical evidence must remain gross-only and unapproved")
    if not isinstance(rows, list) or tuple(row.get("gp") for row in rows) != EXPECTED:
        raise ValueError("V292 must contain exactly the two historical German rounds")
    for row in rows:
        if row.get("median_gross_excess_including_stationary_s", 0) <= 0:
            raise ValueError(f"V292 missing gross evidence for {row.get('gp')}")
        if row.get("official_median_total_pit_passage_s", 0) <= 0:
            raise ValueError(f"V292 missing FIA total passage for {row.get('gp')}")
        if row.get("status") != "gross_only_historical_no_stationary":
            raise ValueError(f"V292 invalid status for {row.get('gp')}")
    return payload


def get_historical_gross_only_pit_loss_v292(gp: str) -> dict[str, Any] | None:
    for row in load_historical_gross_only_pit_loss_v292()["records"]:
        if row["gp"] == gp:
            return dict(row)
    return None


__all__ = ["load_historical_gross_only_pit_loss_v292", "get_historical_gross_only_pit_loss_v292"]
