"""Collect V292 per-stop paired-lap loss candidates for all 18 GP."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V292.empirical_pit_loss_candidate_v292 import collect_pit_loss_candidates_v292

out = Path("artifacts/v292_pit_loss_candidates.json")
out.parent.mkdir(parents=True, exist_ok=True)
records = []
for gp in OFFICIAL_GPS:
    try:
        row = collect_pit_loss_candidates_v292(gp)
        records.append(row)
        print(
            f"{gp}: pit_events={row['pit_event_count']} paired={row['paired_event_count']} "
            f"net_candidate={row['net_candidate_event_count']} "
            f"median={row['median_net_pit_loss_candidate_s']} "
            f"gross_only={row['gross_only_event_count']}"
        )
    except Exception as exc:
        records.append({
            "gp": gp, "status": "unavailable",
            "error_type": type(exc).__name__, "error": str(exc),
        })
        print(f"{gp}: UNAVAILABLE {type(exc).__name__}: {exc}")

net_gp = sum(
    row.get("net_candidate_event_count", 0) > 0
    for row in records
)
report = {
    "reference_version": "V292",
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "expected_gp_count": len(OFFICIAL_GPS),
    "gp_with_net_candidates": net_gp,
    "gp_with_any_paired_events": sum(row.get("paired_event_count", 0) > 0 for row in records),
    "gp_unavailable": sum(row.get("status") == "unavailable" for row in records),
    "approved_for_v91": False,
    "records": records,
    "global_limitations": [
        "Exploratory paired-lap pace comparison is not an approved calibration.",
        "Adjacent-lap baselines are affected by traffic, tyre age/compound, fuel, weather and race control.",
        "No candidate is bound to V91 pit_lane_loss_s.",
        "German 2019/2020 events lack stop_duration, so only gross excess is retained.",
    ],
}
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(
    f"V292_SUMMARY gp={len(records)}/{len(OFFICIAL_GPS)} "
    f"net_candidate_gp={net_gp} unavailable={report['gp_unavailable']} "
    f"approved_for_v91={report['approved_for_v91']}"
)
