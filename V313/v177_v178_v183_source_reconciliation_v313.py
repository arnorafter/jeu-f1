"""V313: source-lineage and cross-version invariants for V177/V178/V183.

Values are copied from the committed V177 and V178 CSV files and V183 JSON.
This is a diagnostic reconciliation only; it does not select a definition or
produce pilot seconds.
"""
FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
BASE_CIRCUITS = ("Bahrain", "Silverstone", "Spa")
OVERLAP_CIRCUITS = ("Canada", "Japan", "Austria")

# (strong, medium, fast, slow, out, relaunch), metres.
V177 = {
    "Bahrain": (2131.468, 2539.441, 2552.325, 2455.660, 710.305, 764.191),
    "Silverstone": (724.039, 2380.796, 5642.061, 3162.228, 15.967, 2549.980),
    "Spa": (1508.767, 3459.883, 8909.465, 3125.337, 453.630, 2736.609),
}
V178 = {
    "Bahrain": (2131.468, 2539.441, 2552.325, 2455.660, 2117.241, 9539.583),
    "Silverstone": (724.039, 2380.796, 5642.061, 3162.228, 203.931, 10213.142),
    "Spa": (1508.767, 3459.883, 8909.465, 3125.337, 1933.476, 6053.113),
}
V178_OVERLAP = {
    "Canada": (2136.443, 1833.672, 5355.577, 2268.699, 0.0, 5984.688),
    "Japan": (763.015, 2851.021, 7373.436, 2733.884, 0.0, 3575.656),
    "Austria": (1223.181, 1948.171, 4843.050, 2153.519, 1333.795, 5029.746),
}
V183_BROAD = {
    "Canada": (2028.1, 2081.0, 5238.7, 1897.4, 2774.2, 3862.1),
    "Japan": (891.3, 3193.5, 7276.1, 2399.9, 3833.2, 4438.7),
    "Austria": (1288.7, 2240.3, 4712.4, 1852.2, 2200.5, 4011.1),
}


def build_reconciliation_v313():
    rows = []
    for circuit in BASE_CIRCUITS:
        for i, feature in enumerate(FEATURES):
            a, b = V177[circuit][i], V178[circuit][i]
            rows.append({
                "comparison": "V177_to_V178",
                "circuit": circuit, "feature": feature,
                "v177_m": a, "v178_m": b, "delta_m": round(b-a, 3),
                "unchanged": abs(a-b) < 0.0005,
            })
    for circuit in OVERLAP_CIRCUITS:
        for i, feature in enumerate(FEATURES):
            a, b = V178_OVERLAP[circuit][i], V183_BROAD[circuit][i]
            rows.append({
                "comparison": "V178_to_V183_broad",
                "circuit": circuit, "feature": feature,
                "v178_m": a, "v183_broad_m": b,
                "delta_m": round(b-a, 3),
                "unchanged": abs(a-b) < 0.051,
            })
    return {
        "rows": rows,
        "v177_v178_base_unchanged_braking_corner_cells": sum(
            r["unchanged"] for r in rows
            if r["comparison"] == "V177_to_V178"
            and r["feature"] in FEATURES[:4]
        ),
        "v177_v178_base_changed_acceleration_cells": sum(
            not r["unchanged"] for r in rows
            if r["comparison"] == "V177_to_V178"
            and r["feature"] in FEATURES[4:]
        ),
        "v178_v183_overlap_changed_braking_corner_cells": sum(
            not r["unchanged"] for r in rows
            if r["comparison"] == "V178_to_V183_broad"
            and r["feature"] in FEATURES[:4]
        ),
        "v178_v183_overlap_changed_acceleration_cells": sum(
            not r["unchanged"] for r in rows
            if r["comparison"] == "V178_to_V183_broad"
            and r["feature"] in FEATURES[4:]
        ),
        "conclusion": (
            "V178 preserves the V177 braking and corner volumes exactly on the "
            "three shared base circuits; its changed volumes there are the two "
            "acceleration categories. V183 broad differs from V178 on all six "
            "categories across the three overlap circuits. The retained V178 "
            "Python file is a validator, not the original replay generator. "
            "The V183 replay code is available, but reproducing V178 interval "
            "allocation still requires the original V178 generator or raw "
            "interval-level intermediate outputs."
        ),
        "promotion_allowed": False,
        "pilot_seconds_or_coefficients_modified": False,
    }


def validate_reconciliation_v313():
    a = build_reconciliation_v313()
    if a["v177_v178_base_unchanged_braking_corner_cells"] != 12:
        raise ValueError("V177/V178 must match on 12 braking/corner cells")
    if a["v177_v178_base_changed_acceleration_cells"] != 6:
        raise ValueError("V177/V178 acceleration deltas must cover 6 cells")
    if a["v178_v183_overlap_changed_braking_corner_cells"] != 12:
        raise ValueError("V178/V183 must expose all 12 braking/corner differences")
    if a["v178_v183_overlap_changed_acceleration_cells"] != 6:
        raise ValueError("V178/V183 must expose all 6 acceleration differences")
    if len(a["rows"]) != 36 or a["promotion_allowed"] or a["pilot_seconds_or_coefficients_modified"]:
        raise ValueError("V313 scope/governance invariant failed")
    return {k: a[k] for k in (
        "v177_v178_base_unchanged_braking_corner_cells",
        "v177_v178_base_changed_acceleration_cells",
        "v178_v183_overlap_changed_braking_corner_cells",
        "v178_v183_overlap_changed_acceleration_cells",
        "promotion_allowed",
    )}


__all__ = ["build_reconciliation_v313", "validate_reconciliation_v313"]
