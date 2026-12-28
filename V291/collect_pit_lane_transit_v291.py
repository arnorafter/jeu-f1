"""Collect raw OpenF1 pit-lane transit evidence without calling it net loss."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V291.openf1_pit_lane_transit_v291 import fetch_openf1_pit_lane_transit_v291

output = Path("artifacts/v291_pit_lane_transit.json")
output.parent.mkdir(parents=True, exist_ok=True)
records = []
for gp in OFFICIAL_GPS:
    try:
        record = fetch_openf1_pit_lane_transit_v291(gp)
        records.append({"status": "ok", **record})
        print(f"OK {gp}: transit={record['pit_lane_transit_s']}s samples={record['sample_count']}")
    except Exception as exc:
        records.append({"gp": gp, "status": "unavailable", "error_type": type(exc).__name__, "error": str(exc)})
        print(f"UNAVAILABLE {gp}: {type(exc).__name__}: {exc}")
success = sum(row["status"] == "ok" for row in records)
report = {
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "source": "OpenF1 pit endpoint",
    "session": "R",
    "expected_gp_count": len(OFFICIAL_GPS),
    "successful_gp_count": success,
    "unavailable_gp_count": len(records) - success,
    "complete": success == len(OFFICIAL_GPS),
    "semantics": "raw pit-lane transit = lane_duration - stop_duration; not net loss vs on-track",
    "records": records,
}
output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"V291_TRANSIT_SUMMARY success={success}/{len(OFFICIAL_GPS)} unavailable={len(records)-success} complete={report['complete']}")
