import json
from pathlib import Path
def test_v328_summary_integrity():
 d=json.loads(Path("V328/tumftm_openf1_alignment_summary_v328.json").read_text(encoding="utf-8"))
 assert d["version"]=="V328"
 assert d["summary"]["mapped_circuits"]==11
 assert d["summary"]["aligned_laps"]==66
 assert d["summary"]["unmapped_raw_circuit"]=="Imola (no TUMFTM V141 centerline)"
 assert len(d["circuits"])==11
 assert all(x["laps"]==6 for x in d["circuits"])
 assert all(x["status"].startswith("DIAGNOSTIC_ONLY") for x in d["circuits"])
 assert d["method"]["interpolation"] is False
 assert d["method"]["thresholds"]=="none; diagnostic only"
 abu=next(x for x in d["circuits"] if x["circuit"]=="Abu Dhabi")
 zand=next(x for x in d["circuits"] if x["circuit"]=="Zandvoort")
 assert abu["max_rmse_m"]==9.760
 assert zand["max_rmse_m"]==4.355
