from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V235.f1_full_18_gp_driver_chronometry_v235 import (
    DIRECT_SCORE_KEYS, validate_approved_inputs_v235,
)

def inputs():
    names = [f"Driver {i:02d}" for i in range(18)]
    drivers = [{"driver": name} for name in names]
    scores = {name: {key: 75 for key in DIRECT_SCORE_KEYS} for name in names}
    coefficients = {"FP": 0.001125, "FM": 0.000954, "VR": 0.000050,
                    "VL": 0.002721, "AP": 0.002414, "AM": 0.001736}
    circuits = {gp: {"source": "approved"} for gp in OFFICIAL_GPS}
    return drivers, scores, coefficients, circuits

def test_accepts_exact_18_drivers_and_18_grands_prix():
    result = validate_approved_inputs_v235(*inputs())
    assert result["driver_count"] == 18
    assert result["grand_prix_count"] == 18
    assert result["input_values_modified"] is False
    assert result["coefficients_modified"] is False

def test_rejects_reduced_calendar():
    drivers, scores, coefficients, circuits = inputs()
    circuits.pop(OFFICIAL_GPS[-1])
    try:
        validate_approved_inputs_v235(drivers, scores, coefficients, circuits)
    except ValueError as exc:
        assert "all 18 official Grand Prix" in str(exc)
    else:
        raise AssertionError("A 17-GP calendar must be rejected")

def test_rejects_missing_direct_driver_score():
    drivers, scores, coefficients, circuits = inputs()
    scores[drivers[0]["driver"]].pop(DIRECT_SCORE_KEYS[-1])
    try:
        validate_approved_inputs_v235(drivers, scores, coefficients, circuits)
    except ValueError as exc:
        assert "direct chronometric scores incomplete" in str(exc)
    else:
        raise AssertionError("Missing direct scores must be rejected")
