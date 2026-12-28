"""Collect raw OpenF1 pit-lane transit evidence without calling it net loss."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V291.openf1_pit_lane_transit_v291 import fetch_openf1_pit_lane_transit_v291, load_fia_historical_pit_duration_v291

output = Path("artifacts/v291_pit_lane_transit.json")
output.parent.mkdir(parents=True, exist_ok=True)
records = []
for gp in OFFICIAL_GPS:
    try:
        if gp in ("Hockenheim", "Nürburgring"):
            record = load_fia_historical_pit_duration_v291(gp)
            records.append({"status": "total_only", **record})
            print(f"TOTAL ONLY {gp}: pit passage={record['pit_lane_total_duration_s']}s samples={record['sample_count']}")
        else:
            record = fetch_openf1_pit_lane_transit_v291(gp)
            records.append({"status": "transit_available", **record})
            print(f"OK {gp}: transit={record['pit_lane_transit_s']}s samples={record['sample_count']}")
    except Exception as exc:
        records.append({"gp": gp, "status": "unavailable", "error_type": type(exc).__name__, "error": str(exc)})
        print(f"UNAVAILABLE {gp}: {type(exc).__name__}: {exc}")
total_only = sum(row["status"] == "total_only" for row in records)
transit = sum(row["status"] == "transit_available" for row in records)
report = {
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "source": "OpenF1 pit endpoint and FIA German race pit-stop reports",
    "session": "R",
    "expected_gp_count": len(OFFICIAL_GPS),
    "total_duration_gp_count": total_only + transit,
    "transit_gp_count": transit,
    "total_only_gp_count": total_only,
    "unavailable_gp_count": len(records) - total_only - transit,
    "complete": transit == len(OFFICIAL_GPS),
    "semantics": "OpenF1 transit=lane_duration-stop_duration; FIA German reports provide total passage only; neither is net loss vs on-track",
    "records": records,
}
output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"V291_TRANSIT_SUMMARY total_duration={total_only+transit}/{len(OFFICIAL_GPS)} transit_only={transit}/{len(OFFICIAL_GPS)} unavailable={report['unavailable_gp_count']} complete={report['complete']}")
