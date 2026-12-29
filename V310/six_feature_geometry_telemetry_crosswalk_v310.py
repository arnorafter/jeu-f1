"""V310 — six-feature geometry/telemetry crosswalk for the 18-GP calendar.

V174 geometry-derived candidate volumes are joined to V307 empirical telemetry
availability. Geometry candidates remain proxies and telemetry remains separate.
This module deliberately calculates no pilot seconds and changes no V4 values.
"""
from __future__ import annotations

from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307
from V174.six_feature_geometry_v174 import SIX_FEATURE_GEOMETRY_V174

FEATURE_FIELDS = (
    "braking_performance_strong_m",
    "braking_mastery_medium_m",
    "fast_corner_m",
    "slow_corner_m",
    "acceleration_out_corner_m",
    "acceleration_relaunch_m",
)

V174_TO_V307 = {
    "Abu Dhabi": "Abu Dhabi",
    "Mexico": "Mexico",
    "Canada": "Canada",
    "Brazil": "Brazil",
    "Australia": "Australia",
    "Silverstone": "Silverstone",
    "Monza": "Monza",
    "Imola": "Imola",
    "Espagne": "Espagne",
    "Autriche": "Autriche",
    "Hockenheim": "Hockenheim",
    "Nürburgring": "Nürburgring",
    "Zandvoort": "Zandvoort",
    "Japon": "Japon",
    "Belgique": "Belgique",
    "Bahreïn": "Bahreïn",
    "États-Unis": "États-Unis",
    "Chine": "Chine",
}


def build_six_feature_crosswalk_v310() -> tuple[dict, ...]:
    telemetry = {row["gp"]: row for row in CIRCUIT_DEMAND_V307}
    geometry = {row["circuit"]: row for row in SIX_FEATURE_GEOMETRY_V174}
    if set(V174_TO_V307) != set(geometry):
        raise ValueError("V310 mapping does not cover the V174 18-GP geometry matrix")
    if set(V174_TO_V307.values()) != set(telemetry):
        raise ValueError("V310 mapping does not cover the V307 18-GP telemetry inventory")
    rows = []
    for geometry_gp, telemetry_gp in V174_TO_V307.items():
        g, t = geometry[geometry_gp], telemetry[telemetry_gp]
        rows.append({
            "gp": telemetry_gp,
            "geometry_source_gp": geometry_gp,
            "geometry_candidate_status": "GEOMETRY_DERIVED_CANDIDATE_NOT_VALIDATED",
            "geometry_length_m": g["geometry_length_m"],
            "reference_length_m": g["reference_length_m"],
            "assigned_share_pct": g["assigned_share_pct"],
            "feature_lengths_m": {field: g[field] for field in FEATURE_FIELDS},
            "telemetry_kind": t["telemetry_kind"],
            "telemetry_valid_samples": t.get("valid_samples"),
            "brake_active_time_pct": t["brake_active_time_pct"],
            "brake_active_distance_pct": t["brake_active_distance_pct"],
            "full_throttle_time_pct": t["full_throttle_time_pct"],
            "full_throttle_distance_pct": t["full_throttle_distance_pct"],
            "telemetry_and_geometry_are_separate": True,
        })
    return tuple(rows)


SIX_FEATURE_CROSSWALK_V310 = build_six_feature_crosswalk_v310()


def validate_six_feature_crosswalk_v310() -> None:
    if len(SIX_FEATURE_CROSSWALK_V310) != 18:
        raise ValueError("V310 must contain exactly 18 GPs")
    if len({row["gp"] for row in SIX_FEATURE_CROSSWALK_V310}) != 18:
        raise ValueError("V310 contains duplicate GPs")
    for row in SIX_FEATURE_CROSSWALK_V310:
        if set(row["feature_lengths_m"]) != set(FEATURE_FIELDS):
            raise ValueError(f"{row['gp']}: incomplete six-feature geometry")
        if any(value < 0 for value in row["feature_lengths_m"].values()):
            raise ValueError(f"{row['gp']}: negative geometry candidate volume")
        if row["geometry_candidate_status"] != "GEOMETRY_DERIVED_CANDIDATE_NOT_VALIDATED":
            raise ValueError(f"{row['gp']}: geometry candidate status was changed")
        if not row["telemetry_and_geometry_are_separate"]:
            raise ValueError(f"{row['gp']}: source separation invariant failed")
        if row["telemetry_kind"] == "geometry_only":
            for field in ("telemetry_valid_samples", "brake_active_time_pct",
                          "brake_active_distance_pct", "full_throttle_time_pct",
                          "full_throttle_distance_pct"):
                if row[field] is not None:
                    raise ValueError(f"{row['gp']}: geometry-only telemetry was imputed")
        if row["telemetry_kind"] == "aggregate":
            if row["brake_active_distance_pct"] is not None or row["full_throttle_distance_pct"] is not None:
                raise ValueError(f"{row['gp']}: aggregate distance telemetry was imputed")


validate_six_feature_crosswalk_v310()
