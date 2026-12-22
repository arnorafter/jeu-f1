import json
from pathlib import Path
REPORT = Path(__file__).with_name("v183_reproduction_gate.json")
def test_v183_is_blocked_until_v178_is_reproduced():
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    assert data["status"] == "BLOCKED_PENDING_REPRODUCTION_OF_V178_EVENT_SEGMENTATION"
    assert data["extension_scope"]["total_laps"] == 36
    assert data["extension_scope"]["all_six_pass_v182_alignment_gate"] is True
    assert len(data["reproduction_controls"]) == 3
    assert all(x["result"] == "FAIL" for x in data["reproduction_controls"])
    assert data["decision"]["publish_new_six_feature_volumes"] is False
def test_governance_is_unchanged():
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    g = data["governance"]
    assert g["2024_drivers_are_instrumentation_only"] is True
    assert g["game_driver_scores_used"] is False
    assert g["pilot_seconds_calculated"] is False
    assert g["coefficients_modified"] is False
    assert g["qualification_characteristic_started"] is False
