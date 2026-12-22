import json
from pathlib import Path
REPORT = Path(__file__).with_name("v187_candidate_exposure_12_circuits.json")
def test_scope_and_alignment():
    d=json.loads(REPORT.read_text(encoding="utf-8"))
    assert d["status"]=="DIAGNOSTIC_ONLY_NOT_VALIDATED"
    assert d["scope"]["circuits"]==12 and d["scope"]["laps"]==72
    assert len(d["circuits"])==12
    assert all(c["laps"]==6 for c in d["circuits"])
    assert all(c["alignment_rmse_first_lap_m"]<10 for c in d["circuits"])
    assert d["project_coverage"]["total_circuits"]==18
def test_v178_gate_remains_blocked():
    d=json.loads(REPORT.read_text(encoding="utf-8"))
    assert d["v178_reproduction"]["passed"] is False
    assert set(d["v178_reproduction"]["comparison"])=={"canada","japan","austria"}
def test_no_game_parameters_or_qualification_changes():
    d=json.loads(REPORT.read_text(encoding="utf-8"))
    g=d["governance"]
    assert g["pilot_scores_used"] is False
    assert g["pilot_seconds_calculated"] is False
    assert g["coefficients_modified"] is False
    assert g["qualification_started"] is False
    assert g["candidate_volumes_final"] is False
