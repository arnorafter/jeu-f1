"""V235 — full 18-GP driver chronometry integration contract.

This module deliberately consumes the already-approved driver scores and
coefficient set as inputs. It does not derive, normalize, rebalance, or replace
any score or coefficient. All 18 official Grand Prix are mandatory.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

DIRECT_SCORE_KEYS = (
    "braking_performance",
    "braking_mastery",
    "fast_corner_performance",
    "slow_corner_performance",
    "acceleration_performance",
    "acceleration_mastery",
)
GENERAL_PROFILE_KEYS = (
    "setup", "overtaking", "defense", "qualifying", "risk",
    "tyre_management", "fast_corner", "slow_corner", "tactics",
    "pressure", "dry", "wet",
)


def validate_approved_inputs_v235(
    drivers: Sequence[Mapping[str, Any]],
    direct_scores: Mapping[str, Mapping[str, int]],
    coefficients: Mapping[str, float],
    circuit_inputs: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """Validate completeness while preserving all supplied approved values."""
    if len(drivers) != 18:
        raise ValueError(f"V235 requires exactly 18 drivers; received {len(drivers)}")
    names = [str(row["driver"]) for row in drivers]
    if len(set(names)) != 18:
        raise ValueError("V235 requires 18 unique drivers")

    if set(direct_scores) != set(names):
        raise ValueError("V235 direct-score roster must match the 18 official drivers")
    for name in names:
        row = direct_scores[name]
        if set(row) != set(DIRECT_SCORE_KEYS):
            raise ValueError(f"V235 direct chronometric scores incomplete for {name}")
        if any(type(row[key]) is not int for key in DIRECT_SCORE_KEYS):
            raise ValueError(f"V235 direct chronometric scores must remain integer values for {name}")

    if not coefficients or any(not isinstance(v, (int, float)) for v in coefficients.values()):
        raise ValueError("V235 requires the exact approved numeric coefficient set")

    if set(circuit_inputs) != set(OFFICIAL_GPS):
        missing = [gp for gp in OFFICIAL_GPS if gp not in circuit_inputs]
        unexpected = [gp for gp in circuit_inputs if gp not in OFFICIAL_GPS]
        raise ValueError(
            "V235 requires circuit inputs for all 18 official Grand Prix; "
            f"missing={missing}, unexpected={unexpected}"
        )
    for gp in OFFICIAL_GPS:
        if not circuit_inputs[gp]:
            raise ValueError(f"V235 empty circuit input for {gp}")

    return {
        "version": "V235",
        "driver_count": 18,
        "grand_prix_count": 18,
        "direct_score_fields": list(DIRECT_SCORE_KEYS),
        "general_profile_fields": list(GENERAL_PROFILE_KEYS),
        "coefficient_names": list(coefficients),
        "grand_prix_order": list(OFFICIAL_GPS),
        "input_values_modified": False,
        "coefficients_modified": False,
        "missing_driver_scores": [],
        "missing_grand_prix": [],
        "status": "INPUTS_COMPLETE_FOR_18_GP_CALCULATION",
    }


__all__ = [
    "DIRECT_SCORE_KEYS",
    "GENERAL_PROFILE_KEYS",
    "validate_approved_inputs_v235",
]
