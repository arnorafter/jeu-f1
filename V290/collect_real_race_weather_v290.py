"""Collect real FastF1 race-session weather for every official GP.

Writes a complete JSON report, preserving per-GP errors instead of fabricating
or silently omitting unavailable observations.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V290.race_weather_reference_v290 import load_race_weather_v290

output = Path("artifacts/v290_race_weather_collection.json")
output.parent.mkdir(parents=True, exist_ok=True)
records = []
for gp in OFFICIAL_GPS:
    try:
        record = load_race_weather_v290(gp)
        records.append({"status": "ok", **record})
        print(f"OK {gp}: {record['season_year']} air={record['air_temp_c']}C track={record['track_temp_c']}C samples={record['sample_count']}")
    except Exception as exc:  # retain every failure in the auditable report
        records.append({"gp": gp, "status": "error", "error_type": type(exc).__name__, "error": str(exc)})
        print(f"ERROR {gp}: {type(exc).__name__}: {exc}")
ok = sum(row["status"] == "ok" for row in records)
report = {
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "source": "OpenF1/FastF1 historical race-session weather",
    "session": "R",
    "expected_gp_count": len(OFFICIAL_GPS),
    "successful_gp_count": ok,
    "failed_gp_count": len(records) - ok,
    "complete": len(records) == len(OFFICIAL_GPS) and ok == len(OFFICIAL_GPS),
    "records": records,
}
output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
print(f"V290_COLLECTION_SUMMARY success={ok}/{len(OFFICIAL_GPS)} failed={len(records)-ok} complete={report['complete']}")
if not report["complete"]:
    raise SystemExit("V290 real weather collection incomplete; inspect the uploaded JSON artifact.")
