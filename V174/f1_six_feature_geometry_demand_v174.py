"""V174 audit of six exclusive, geometry-derived circuit demand volumes.

This is a candidate exposure matrix only. It does not convert pilot scores to
seconds and does not change any frozen coefficient or game rule.
"""
from __future__ import annotations
from typing import Any

FEATURES = (
    "strong_braking_m", "medium_braking_m", "fast_corner_m",
    "slow_corner_m", "acceleration_out_corner_m", "acceleration_relaunch_m",
)
EXPECTED_GLOBAL = {
    "strong_braking_m": 19612.726686,
    "medium_braking_m": 21871.521662,
    "fast_corner_m": 16888.618849,
    "slow_corner_m": 11270.846875,
    "acceleration_out_corner_m": 5485.367843,
    "acceleration_relaunch_m": 7954.667625,
}


def audit_six_feature_geometry_manifest_v174(data: dict[str, Any]) -> dict[str, Any]:
    circuits = data["circuits"]
    if len(circuits) != 18 or len({c["circuit"] for c in circuits}) != 18:
        raise ValueError("V174 requires exactly 18 unique game circuits")
    if data["target_roster"]["drivers"] != 18 or data["target_roster"]["teams"] != 6:
        raise ValueError("V174 must retain the 18 game-driver / 6-team target")
    if data["target_roster"]["six_game_driver_scores_available"]:
        raise ValueError("V174 cannot claim six pilot scores are available")
    if len(data["target_roster"]["six_direct_characteristics"]) != 6:
        raise ValueError("V174 must retain exactly six direct characteristics")

    sums = {feature: 0.0 for feature in FEATURES}
    counts = {feature: 0 for feature in FEATURES}
    total_track = 0.0
    total_unassigned = 0.0
    for circuit in circuits:
        lengths = circuit["feature_lengths_m"]
        portion_counts = circuit["feature_portion_counts"]
        if set(lengths) != set(FEATURES) or set(portion_counts) != set(FEATURES):
            raise ValueError(f"Six-feature schema mismatch for {circuit['circuit']}")
        assigned = sum(float(lengths[f]) for f in FEATURES)
        track = float(circuit["geometry_length_m"])
        unassigned = float(circuit["unassigned_length_m"])
        if abs(assigned + unassigned - track) > 0.02:
            raise ValueError(f"Exclusive length accounting fails for {circuit['circuit']}")
        if any(float(lengths[f]) < 0 for f in FEATURES):
            raise ValueError("Negative feature length")
        if any(int(portion_counts[f]) < 0 for f in FEATURES):
            raise ValueError("Negative feature portion count")
        total_track += track
        total_unassigned += unassigned
        for f in FEATURES:
            sums[f] += float(lengths[f])
            counts[f] += int(portion_counts[f])
        if not circuit.get("geometry_quality") or not circuit.get("geometry_source"):
            raise ValueError(f"Geometry provenance missing for {circuit['circuit']}")

    for f, expected in EXPECTED_GLOBAL.items():
        if abs(sums[f] - expected) > 0.01:
            raise ValueError(f"Global total mismatch for {f}")
    if data["source"]["geometry_portions"] != 1455:
        raise ValueError("Expected 1,455 geometry portions")
    if data["global_totals"]["portions"] != 1455:
        raise ValueError("Manifest portion total mismatch")
    if data["global_totals"]["pilot_seconds_calculated"] if "pilot_seconds_calculated" in data["global_totals"] else False:
        raise ValueError("Pilot seconds must not be calculated in V174")
    return {
        "circuits": 18,
        "geometry_portions": 1455,
        "track_length_m": total_track,
        "feature_lengths_m": sums,
        "feature_portion_counts": counts,
        "unassigned_length_m": total_unassigned,
        "assigned_share_pct": 100.0 * (total_track-total_unassigned)/total_track,
        "pilot_seconds_calculated": False,
        "coefficients_modified": False,
    }


__all__ = ["FEATURES", "audit_six_feature_geometry_manifest_v174"]
