"""V314: compare the executable V183 replay contract with V177/V178 manifests.

This module records only method statements directly present in committed source
manifests/scripts. It deliberately does not infer a root cause for numerical
differences when source samples or geometry differ.
"""
V177 = {
    "braking_threshold_mps2": 22.222222,
    "smoothing_window_s": (0.75, 1.25),
    "max_internal_gap_s": 0.75,
    "brake_active_share": 0.50,
    "strong_medium_split": "fixed threshold inherited from V176/V177 calibration",
    "out_corner_radius_m": 50.0,
    "out_corner_distance_m": 120.0,
    "out_corner_throttle_rule": "throttle increase >=10 points",
    "relaunch_radius_m": (50.0, 100.0),
    "relaunch_distance_m": 120.0,
    "relaunch_throttle_rule": "mean throttle >=95%",
    "scope_circuits": ("Bahrain", "Silverstone", "Spa"),
}
V178 = {
    "braking_threshold_mps2": 22.222222,
    "smoothing_window_s": (0.75, 1.25),
    "max_internal_gap_s": 0.75,
    "brake_active_share": 0.50,
    "strong_medium_split": "fixed threshold inherited from V177 calibration",
    "out_corner_radius_m": 80.0,
    "out_corner_distance_m": 250.0,
    "out_corner_throttle_rule": "mean throttle >=60%",
    "relaunch_radius_m": (80.0, 250.0),
    "relaunch_distance_m": 120.0,
    "relaunch_throttle_rule": "mean throttle >=95%",
    "scope_circuits": ("Bahrain", "Silverstone", "Spa", "Canada", "Japan", "Monza", "Austria"),
}
V183 = {
    "braking_threshold_mps2": 22.222222,
    "smoothing_window_s": (0.75, 1.25),
    "max_internal_gap_s": 0.75,
    "brake_active_share": 0.50,
    "strong_medium_split": "deceleration >=22.222222 m/s2 when brake active",
    "out_corner_radius_m": 80.0,
    "out_corner_distance_m": 250.0,
    "out_corner_throttle_rule": "mean throttle >=60%",
    "relaunch_radius_m": (80.0, 250.0),
    "relaunch_distance_m": 120.0,
    "relaunch_throttle_rule": "mean throttle >=95%",
    "scope_circuits": ("Australia", "Austria", "Spain", "Brazil", "Canada", "China", "Japan", "Mexico", "USA"),
    "allocation": "braking > corner > acceleration; split intervals by centreline distance",
}

def compare_method_contracts_v314():
    fields = (
        "braking_threshold_mps2", "smoothing_window_s",
        "max_internal_gap_s", "out_corner_radius_m",
        "out_corner_distance_m", "out_corner_throttle_rule",
        "relaunch_radius_m", "relaunch_distance_m",
        "relaunch_throttle_rule",
    )
    rows = []
    for field in fields:
        rows.append({
            "field": field,
            "v177": V177.get(field),
            "v178": V178.get(field),
            "v183": V183.get(field),
            "v177_equals_v178": V177.get(field) == V178.get(field),
            "v178_equals_v183": V178.get(field) == V183.get(field),
        })
    return {
        "rows": rows,
        "v178_v183_same_acceleration_contract": all(
            V178[k] == V183[k] for k in (
                "out_corner_radius_m", "out_corner_distance_m",
                "out_corner_throttle_rule", "relaunch_radius_m",
                "relaunch_distance_m", "relaunch_throttle_rule",
            )
        ),
        "brake_active_share_gate_common": V177["brake_active_share"] == V178["brake_active_share"] == V183["brake_active_share"] == 0.50,
        "v183_scope_circuits": len(V183["scope_circuits"]),
        "v178_scope_circuits": len(V178["scope_circuits"]),
        "common_circuits": tuple(x for x in V178["scope_circuits"] if x in V183["scope_circuits"]),
        "numerical_root_cause_established": False,
        "promotion_allowed": False,
    }

def validate_method_contracts_v314():
    r = compare_method_contracts_v314()
    if not r["v178_v183_same_acceleration_contract"]:
        raise ValueError("V178/V183 broad acceleration method mismatch")
    if not r["brake_active_share_gate_common"]:
        raise ValueError("Brake-active share gate differs across the three contracts")
    if r["common_circuits"] != ("Canada", "Japan", "Austria"):
        raise ValueError("Unexpected overlap between retained V178 and V183 scopes")
    if r["numerical_root_cause_established"] or r["promotion_allowed"]:
        raise ValueError("V314 must remain diagnostic only")
    return r

__all__ = ["compare_method_contracts_v314", "validate_method_contracts_v314"]
