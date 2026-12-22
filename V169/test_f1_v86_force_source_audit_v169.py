from types import SimpleNamespace
import pytest
from f1_v86_force_source_audit_v169 import (
    SOURCE_CAPABILITIES_V169, ForceSourceUnavailableV169,
    WheelForceEvidenceV169, resolve_wheel_force_v169,
    require_v40_v41_force_source_v169, audit_v86_ledger_fields_v169,
)

def test_v169_audit_distinguishes_condition_indicators_from_force_sources():
    items={x.quantity:x for x in SOURCE_CAPABILITIES_V169}
    assert items["fuel_mass"].available_in_v40_v41_v86
    assert items["tyre_wear"].available_in_v40_v41_v86
    assert items["engine_component_health"].available_in_v40_v41_v86
    assert not items["wheel_torque"].available_in_v40_v41_v86
    assert not items["tyre_friction_coefficient"].available_in_v40_v41_v86
    assert not items["normal_load"].available_in_v40_v41_v86
    assert not items["brake_force"].available_in_v40_v41_v86

def test_v169_refuses_to_turn_engine_health_into_power_or_tyre_wear_into_grip():
    with pytest.raises(ForceSourceUnavailableV169,match="no conversion"):
        require_v40_v41_force_source_v169("engine_power")
    with pytest.raises(ForceSourceUnavailableV169,match="no conversion"):
        require_v40_v41_force_source_v169("tyre_friction_coefficient")

def test_v169_resolves_force_from_explicit_wheel_torque_and_tyre_load():
    evidence=WheelForceEvidenceV169("CAR-01",1.25,600.0,.30,1.5,12000.0,
        "CALIBRATED_MODEL","model-calibration:test-fixture")
    result=resolve_wheel_force_v169(evidence)
    assert result.torque_derived_drive_force_n==2000
    assert result.tyre_longitudinal_force_limit_n==18000
    assert result.available_drive_force_n==2000
    assert result.eligible_for_race_physics is True

def test_v169_caps_drive_force_by_tyre_limit_and_marks_test_fixture():
    evidence=WheelForceEvidenceV169("CAR-02",2.0,6000.0,.30,1.5,4000.0,
        "TEST_FIXTURE","synthetic-test")
    result=resolve_wheel_force_v169(evidence)
    assert result.torque_derived_drive_force_n==20000
    assert result.tyre_longitudinal_force_limit_n==6000
    assert result.available_drive_force_n==6000
    assert result.eligible_for_race_physics is False

def test_v169_v86_ledger_audit_reports_only_existing_fields():
    row=SimpleNamespace(fuel_before_kg=10,fuel_after_kg=9,compound="Soft",
        tyre_wear_before=.1,tyre_wear_after=.2,tyre_temperature_after_c=90,
        tyre_physics_delta_s=.5,engine_health={},weighted_engine_health=99,
        engine_risk_index=1)
    result=audit_v86_ledger_fields_v169(row)
    assert all(result.values())
    assert len(result)==10

def test_v169_rejects_bad_units_values_or_unknown_provenance():
    with pytest.raises(ValueError,match="radius"):
        resolve_wheel_force_v169(WheelForceEvidenceV169("CAR",0,10,0,.8,1000,"TEST_FIXTURE","test"))
    with pytest.raises(ValueError,match="provenance"):
        resolve_wheel_force_v169(WheelForceEvidenceV169("CAR",0,10,.3,.8,1000,"INFERRED","test"))
