from V282.tactical_profile_source_audit_v282 import inspect_tactical_rating_source_v282


def test_v282_reports_authoritative_v51_tactical_profile_field_without_mutation():
    result = inspect_tactical_rating_source_v282()
    assert result["driver_count"] == 18
    assert result["source"].startswith("pinned f1_driver_ai_v51.py")
    assert result["ratings_modified"] is False
    assert len(result["profile_fields"]) > 0
    # The candidate is reported from the pinned dataclass; no field name is guessed here.
    print("V282_TACTICAL_PROFILE_SOURCE_AUDIT:", result)


def test_v282_tactical_fuel_rule_matches_validated_one_percent_per_point():
    from V282.tactical_profile_source_audit_v282 import (
        adjusted_fuel_burn_v282, tactic_fuel_multiplier_v282,
    )
    assert tactic_fuel_multiplier_v282(60) == 1.15
    assert tactic_fuel_multiplier_v282(75) == 1.0
    assert tactic_fuel_multiplier_v282(100) == 0.75
    assert adjusted_fuel_burn_v282(2.0, 60) == 2.3
    assert adjusted_fuel_burn_v282(2.0, 75) == 2.0
    assert adjusted_fuel_burn_v282(2.0, 100) == 1.5


def test_v282_rejects_invalid_tactical_ratings_and_base_burn():
    from V282.tactical_profile_source_audit_v282 import (
        adjusted_fuel_burn_v282, tactic_fuel_multiplier_v282,
    )
    for invalid in (59, 101, True, 75.0, "75"):
        try:
            tactic_fuel_multiplier_v282(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid tactical rating accepted: {invalid!r}")
    for invalid in (0, -1, True, float("nan"), float("inf"), "2"):
        try:
            adjusted_fuel_burn_v282(invalid, 75)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid base burn accepted: {invalid!r}")
