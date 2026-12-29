import json
from pathlib import Path
def test_v328_output_is_traceable_and_diagnostic_only():
 p=Path("V328/tumftm_openf1_alignment_diagnostics_v328.json")
 if not p.exists(): return
 d=json.loads(p.read_text(encoding="utf-8"))
 assert d["version"]=="V328"
 assert d["method"]["interpolation"] is False
 assert d["method"]["pass_thresholds"] is None
 assert "does not replace V182" in d["method"]["policy"]
 assert all(x["status"]=="DIAGNOSTIC_ONLY_NO_PROMOTION" for x in d["laps"])
 assert d["summary"]["laps_aligned"]==len(d["laps"])
