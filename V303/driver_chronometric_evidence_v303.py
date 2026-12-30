"""V303 — evidence gate for the six direct driver chronometric traits.

The 12 general V51 roster attributes are not interchangeable with the six
direct lap-time characteristics defined by the V171 source contract. This
module audits source availability only; it does not estimate seconds.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import DRIVER_ATTRIBUTES, load_official_roster_v114
from V171.f1_driver_circuit_source_audit_v171 import (
    DIRECT_TRAITS,
    audit_source_contract_v171,
    load_manifest_v171,
)
from V302.readiness_overlay_v302 import build_new_game_readiness_v302

VERSION = "V303"


def audit_driver_chronometric_evidence_v303() -> dict[str, Any]:
    """Verify roster identity and the missing six-score source without inference."""
    roster = load_official_roster_v114()
    manifest = load_manifest_v171()
    contract = audit_source_contract_v171(manifest)
    roster_names = {row["driver"] for row in roster}
    manifest_names = {
        name for team in manifest["game_roster"] for name in team["drivers"]
    }
    if len(roster) != 18 or len(roster_names) != 18:
        raise ValueError("V303 requires exactly 18 unique official game drivers")
    if roster_names != manifest_names:
        raise ValueError("V303 V114 roster differs from the V171 game-driver source contract")
    if len(DRIVER_ATTRIBUTES) != 12:
        raise ValueError("V303 expected the 12 general V51 profile attributes")
    if tuple(manifest["six_direct_lap_time_characteristics"]) != DIRECT_TRAITS or len(DIRECT_TRAITS) != 6:
        raise ValueError("V303 six direct chronometric traits differ from the V171 contract")

    score_source = manifest["pilot_score_source_status"]
    general_profile_source = manifest.get("sources", {}).get("pilot_profiles")
    if not isinstance(general_profile_source, str) or not general_profile_source:
        raise ValueError("V303 general profile source reference is missing")
    prior_calibration = manifest.get("sources", {}).get("prior_calibration")
    if not isinstance(prior_calibration, str) or "non-validated exploratory" not in prior_calibration:
        raise ValueError("V303 prior calibration provenance is missing or unexpectedly approved")
    if score_source.get("current_roster_file_has_six_direct_scores") is not False:
        raise ValueError("V303 source contract unexpectedly claims direct scores in the general roster")
    if score_source.get("six_direct_scores_joined") is not False:
        raise ValueError("V303 source contract unexpectedly claims a validated six-score join")

    return {
        "version": VERSION,
        "status": "missing_approved_source",
        "game_driver_count": len(roster),
        "general_profile_attribute_count": len(DRIVER_ATTRIBUTES),
        "general_profile_source": general_profile_source,
        "general_profile_scope": "18 game drivers x 12 general attributes; not the six direct chrono scores",
        "contextual_rankings_are_direct_chrono_scores": False,
        "general_profile_attributes": list(DRIVER_ATTRIBUTES),
        "direct_chronometric_trait_count": len(DIRECT_TRAITS),
        "direct_chronometric_traits": list(DIRECT_TRAITS),
        "direct_scores_present_in_general_roster": False,
        "direct_scores_joined_to_game_roster": False,
        "telemetry_circuit_coverage": {
            "circuits": contract["circuits"],
            "continuous": contract["continuous_telemetry"],
            "aggregate_only": contract["aggregate_only"],
            "no_telemetry": contract["no_telemetry"],
        },
        "qualification_characteristic_started": False,
        "seconds_calibration_permitted": False,
        "missing_source_traits": list(DIRECT_TRAITS),
        "prior_calibration_reference": prior_calibration,
        "prior_calibration_status": "non_validated_exploratory",
        "prior_calibration_eligible_as_six_trait_source": False,
        "rule": (
            "Do not derive FP/FM/VR/VL/AP/AM from the 12 general V51 profile traits "
            "or from the 2024 telemetry drivers. Preserve missing direct scores."
        ),
        "production_changes": False,
        "frozen_coefficients_changed": False,
    }


def build_new_game_readiness_v303() -> dict[str, Any]:
    """Expose the evidence gate in readiness while retaining fail-closed policy."""
    report = build_new_game_readiness_v302()
    evidence = audit_driver_chronometric_evidence_v303()
    for item in report["checks"]:
        if item["key"] == "driver_pace":
            item["status"] = "missing"
            item["source"] = "V171 direct-trait source contract + V303 roster/evidence audit"
            item["detail"] = (
                "The 12 general V51/V116 attributes are not the six direct "
                "chronometric characteristics FP/FM/VR/VL/AP/AM. V171 confirms "
                "these six scores are neither present in the roster nor joined "
                "to the 18 game drivers. No score is reconstructed from 2024 "
                "telemetry drivers; no seconds conversion is permitted before "
                "the direct scores are traceable."
            )
    report["missing_categories"] = [
        item["key"] for item in report["checks"] if item["status"] == "missing"
    ]
    report["partial_categories"] = [
        item["key"] for item in report["checks"] if item["status"] == "partial"
    ]
    report["development_categories"] = [
        item["key"] for item in report["checks"]
        if item["status"].startswith("in_development")
    ]
    report["ready_for_simulation"] = False
    report["simulation_started"] = False
    report["readiness_overlay_version"] = VERSION
    report["driver_chronometric_evidence"] = evidence
    report["message"] = (
        "Neutral circuit chronos are available for all 18 circuits. Individual "
        "driver pace remains blocked because the six direct chronometric scores "
        "are not sourced for the 18 game drivers. The production incident/Safety "
        "Car policy is also missing; setup, wet tyres and other integrations "
        "remain in development. Launch is not authorized."
    )
    return report


__all__ = [
    "audit_driver_chronometric_evidence_v303",
    "build_new_game_readiness_v303",
]
