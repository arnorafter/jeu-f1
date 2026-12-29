"""V312: exact numeric reconciliation of V178 and V183 broad outputs.

All source values are copied at their published precision. Deltas are diagnostics;
no source is silently promoted or normalized.
"""
FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
DATA = {
    "Canada": {
        "V178": (2136.443, 1833.672, 5355.577, 2268.699, 0.0, 5984.688),
        "V183_strict": (2028.1, 2081.0, 5238.7, 1897.4, 533.4, 1078.5),
        "V183_broad": (2028.1, 2081.0, 5238.7, 1897.4, 2774.2, 3862.1),
    },
    "Japan": {
        "V178": (763.015, 2851.021, 7373.436, 2733.884, 0.0, 3575.656),
        "V183_strict": (891.3, 3193.5, 7276.1, 2399.9, 551.5, 1687.6),
        "V183_broad": (891.3, 3193.5, 7276.1, 2399.9, 3833.2, 4438.7),
    },
    "Austria": {
        "V178": (1223.181, 1948.171, 4843.05, 2153.519, 1333.795, 5029.746),
        "V183_strict": (1288.7, 2240.3, 4712.4, 1852.2, 430.0, 1362.2),
        "V183_broad": (1288.7, 2240.3, 4712.4, 1852.2, 2200.5, 4011.1),
    },
}


def build_audit_v312():
    rows = []
    for circuit, sources in DATA.items():
        v178, strict, broad = sources["V178"], sources["V183_strict"], sources["V183_broad"]
        for i, feature in enumerate(FEATURES):
            base, s, b = v178[i], strict[i], broad[i]
            rows.append({
                "circuit": circuit, "feature": feature,
                "v178_m": base, "v183_strict_m": s, "v183_broad_m": b,
                "strict_broad_delta_m": round(b - s, 3),
                "broad_vs_v178_delta_m": round(b - base, 3),
                "broad_vs_v178_pct": None if base == 0 else round(100 * (b - base) / base, 2),
                "same_v183_strict_broad": abs(s - b) < 0.051,
            })
    stable = [r for r in rows if r["same_v183_strict_broad"]]
    return {
        "circuits": len(DATA), "features": len(FEATURES), "comparisons": len(rows),
        "v183_braking_corner_values_unchanged_between_strict_broad": len(stable),
        "v183_acceleration_values_changed_between_strict_broad": sum(
            not r["same_v183_strict_broad"] for r in rows
            if r["feature"].startswith("acceleration")
        ),
        "rows": rows,
        "diagnosis": (
            "V183 strict-to-broad changes only the two acceleration categories; "
            "braking and corner outputs are invariant in its archived result. "
            "V178-to-V183 discrepancies also affect braking and corner categories, "
            "so acceleration thresholds alone cannot explain the full mismatch. "
            "The V178 generator is absent from the retained V178 source tree; "
            "its JSON validator is not an executable replay implementation."
        ),
        "promotion_allowed": False,
        "game_scores_or_coefficients_modified": False,
    }


def validate_audit_v312():
    a = build_audit_v312()
    if (a["circuits"], a["features"], a["comparisons"]) != (3, 6, 18):
        raise ValueError("V312 must compare 3 circuits x 6 features")
    if a["v183_braking_corner_values_unchanged_between_strict_broad"] != 12:
        raise ValueError("V183 strict/broad must keep the four non-acceleration features unchanged per circuit")
    if a["v183_acceleration_values_changed_between_strict_broad"] != 6:
        raise ValueError("V183 strict/broad must change both acceleration features per circuit")
    zero_rows = [r for r in a["rows"] if r["v178_m"] == 0]
    if len(zero_rows) != 2 or any(r["broad_vs_v178_pct"] is not None for r in zero_rows):
        raise ValueError("Zero baselines must remain explicit and have no percentage delta")
    if a["promotion_allowed"] or a["game_scores_or_coefficients_modified"]:
        raise ValueError("V312 is diagnostic only")
    return {k: a[k] for k in (
        "circuits", "features", "comparisons",
        "v183_braking_corner_values_unchanged_between_strict_broad",
        "v183_acceleration_values_changed_between_strict_broad",
        "promotion_allowed",
    )}


__all__ = ["DATA", "FEATURES", "build_audit_v312", "validate_audit_v312"]
