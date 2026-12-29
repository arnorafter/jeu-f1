"""V311: source-faithful reconciliation of V177, V178 and V183.

This is a reconciliation ledger, not a recalculation of raw telemetry.
V178's seven-circuit manifest is the reference for the broad event contract;
V183's broad values remain exploratory where they fail to reproduce it.
"""
from __future__ import annotations

FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
COMMON = {
    "Canada": {
        "V178": (2136.443, 1833.672, 5355.577, 2268.699, 0.0, 5984.688),
        "V183_broad": (2028.1, 2081.0, 5238.7, 1897.4, 2774.2, 3862.1),
    },
    "Japan": {
        "V178": (763.015, 2851.021, 7373.436, 2733.884, 0.0, 3575.656),
        "V183_broad": (891.3, 3193.5, 7276.1, 2399.9, 3833.2, 4438.7),
    },
    "Austria": {
        "V178": (1223.181, 1948.171, 4843.05, 2153.519, 1333.795, 5029.746),
        "V183_broad": (1288.7, 2240.3, 4712.4, 1852.2, 2200.5, 4011.1),
    },
}

CONTRACT = {
    "braking_window_s": (0.75, 1.25),
    "max_internal_gap_s": 0.75,
    "brake_active_share_min": 0.50,
    "strong_medium_threshold_mps2": 22.222222,
    "fast_slow_corner_source": "geometric portion class",
    "acceleration_out": {
        "positive_acceleration": True, "mean_throttle_pct_min": 60,
        "post_corner_distance_m": 250, "previous_corner_radius_class_m": (0, 80),
    },
    "relaunch": {
        "positive_acceleration": True, "mean_throttle_pct_min": 95,
        "post_corner_distance_m": 120, "previous_corner_radius_class_m": (80, 250),
    },
    "allocation_priority": ("braking", "corner", "acceleration"),
    "interval_allocation": "split by measured-speed distance; assign each valid interval at most once",
}


def reconcile_v177_v178_v183() -> dict:
    rows = []
    for circuit, values in COMMON.items():
        for feature, v178, v183 in zip(FEATURES, values["V178"], values["V183_broad"]):
            delta = round(v183 - v178, 3)
            pct = None if v178 == 0 else round(100.0 * delta / v178, 2)
            rows.append({
                "circuit": circuit, "feature": feature,
                "v178_m": v178, "v183_broad_m": v183,
                "delta_m": delta, "delta_pct_vs_v178": pct,
                "status": "unreconciled" if abs(delta) > 0.05 else "matched",
            })
    return {
        "circuits_compared": len(COMMON),
        "features_compared": len(FEATURES),
        "comparisons": len(rows),
        "contract": CONTRACT,
        "rows": rows,
        "matched": sum(r["status"] == "matched" for r in rows),
        "unreconciled": sum(r["status"] == "unreconciled" for r in rows),
        "promotion_allowed": False,
        "reason": "V183 broad outputs do not reproduce V178 reference volumes; raw interval-level replay is still required.",
        "governance": {
            "pilot_scores_modified": False, "V4_coefficients_modified": False,
            "game_rules_modified": False, "V177_or_V178_archives_overwritten": False,
        },
    }


def validate_reconciliation_v311() -> dict:
    result = reconcile_v177_v178_v183()
    if result["circuits_compared"] != 3 or result["comparisons"] != 18:
        raise ValueError("V311 must compare six features on Canada, Japan and Austria")
    if result["matched"] + result["unreconciled"] != 18:
        raise ValueError("Every comparison must have an explicit status")
    if result["unreconciled"] == 0:
        raise ValueError("The known V178/V183 mismatch must not be hidden")
    if result["contract"]["strong_medium_threshold_mps2"] != 22.222222:
        raise ValueError("Frozen braking threshold changed")
    if result["promotion_allowed"]:
        raise ValueError("Exploratory V183 data cannot be promoted before replay")
    return {k: result[k] for k in ("circuits_compared", "features_compared", "comparisons", "matched", "unreconciled", "promotion_allowed")}


__all__ = ["COMMON", "CONTRACT", "reconcile_v177_v178_v183", "validate_reconciliation_v311"]
