import json
from pathlib import Path
REPORT=Path(__file__).with_name("v184_historical_alignment_summary.json")
def test_both_missing_circuits_pass_all_six_laps():
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    assert data["summary"]["sessions_passed"]==2
    assert data["summary"]["laps_passed"]==12
    assert len(data["sessions"])==2
    assert all(s["laps_passed"]==6 for s in data["sessions"])
    assert all(l["status"]=="pass" for s in data["sessions"] for l in s["laps"])
def test_quality_gates_and_years_are_explicit():
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    assert {s["year"] for s in data["sessions"]}=={2018,2020}
    assert data["summary"]["max_alignment_rmse_m"]<10
    assert data["summary"]["min_centerline_coverage_pct"]>=95
    assert data["summary"]["min_direction_consistency_pct"]>=95
    assert data["summary"]["min_common_time_coverage_pct"]>=95
    assert data["coordinate_scale_to_meters"]==0.1
    g=data["governance"]
    assert g["historical_samples_are_instrumentation_only"]
    assert not g["game_driver_scores_used"]
    assert not g["pilot_seconds_calculated"]
    assert not g["coefficients_modified"]
    assert not g["qualification_characteristic_started"]
