"""Collect the 16 2025 circuits matching the game's 18-GP roster."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from V293.reference_lap_pit_loss_2025_v293 import (
    EVENT_ROUNDS_2025, collect_reference_lap_2025_v293,
)

rows = []
for gp in EVENT_ROUNDS_2025:
    try:
        row = collect_reference_lap_2025_v293(gp)
        rows.append(row)
        print(
            f"{gp}: green={row['counted_green_stop_count']} "
            f"stationary={row['stationary_available_count']} "
            f"net_candidate={row['median_pit_lane_loss_excluding_stationary_s']}"
        )
    except Exception as exc:
        rows.append({"gp": gp, "status": "unavailable",
                     "error_type": type(exc).__name__, "error": str(exc)})
        print(f"{gp}: UNAVAILABLE {type(exc).__name__}: {exc}")

out = Path("artifacts/v293_reference_lap_pit_loss_2025.json")
out.parent.mkdir(parents=True, exist_ok=True)
report = {
    "reference_version": "V293",
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "expected_gp_count": 16,
    "gp_with_adjusted_candidate": sum(
        row.get("median_pit_lane_loss_excluding_stationary_s") is not None for row in rows
    ),
    "gp_unavailable": sum(row.get("status") == "unavailable" for row in rows),
    "approved_for_v91": False,
    "records": rows,
    "limitations": [
        "No 2025 event exists for Hockenheim or Nürburgring; historical German GP evidence remains separate.",
        "Third-party data and derived lane-loss values require independent audit before simulation binding.",
        "The 2025 event-level medians are not copied as constants; each per-stop stationary value is subtracted before aggregation.",
    ],
}
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(
    f"V293_SUMMARY gp={len(rows)}/16 "
    f"adjusted_candidate_gp={report['gp_with_adjusted_candidate']} "
    f"unavailable={report['gp_unavailable']} approved_for_v91={report['approved_for_v91']}"
)
