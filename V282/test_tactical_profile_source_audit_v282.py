from V282.tactical_profile_source_audit_v282 import inspect_tactical_rating_source_v282


def test_v282_reports_authoritative_v51_tactical_profile_field_without_mutation():
    result = inspect_tactical_rating_source_v282()
    assert result["driver_count"] == 18
    assert result["source"].startswith("pinned f1_driver_ai_v51.py")
    assert result["ratings_modified"] is False
    assert len(result["profile_fields"]) > 0
    # The candidate is reported from the pinned dataclass; no field name is guessed here.
    print("V282_TACTICAL_PROFILE_SOURCE_AUDIT:", result)
