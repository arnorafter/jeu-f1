"""V304 — recovered 18-driver chrono scores with the user-selected V2 coefficients.

V2 is the selected working baseline, not a frozen final calibration.
All effects are expressed in seconds per point per application/event.
A score of 75 is neutral; negative deltas are gains and positive deltas losses.
The seventh R (reflexes) attribute is deliberately outside this chrono model.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import load_official_roster_v114

VERSION = "V304"
COEFFICIENT_VERSION = "V2"
NEUTRAL_SCORE = 75
CHRONO_TRAITS = ("FP", "FM", "VR", "VL", "AP", "AM")
COEFFICIENTS_V2 = {
    "FP": 0.001125,
    "FM": 0.000954,
    "VR": 0.000050,
    "VL": 0.002721,
    "AP": 0.002414,
    "AM": 0.001736,
}
# Historical V2 seasonal reference from the 21/12/2026 18x18 optimization.
# It is retained as a benchmark, not asserted as reproduced by this isolated function.
V2_REFERENCE_SEASON_AVERAGE_DELTAS_S = {
    "Michael Schumacher": -0.103, "Alain Prost": -0.103, "Jenson Button": -0.103,
    "Mika Häkkinen": -0.103, "Juan Pablo Montoya": -0.103,
    "Sebastian Vettel": -0.093, "Nigel Mansell": -0.076, "Lando Norris": -0.072,
    "Kimi Räikkönen": -0.069, "Nelson Piquet": -0.068, "Charles Leclerc": -0.049,
    "Damon Hill": -0.022, "George Russell": -0.002, "Max Verstappen": -0.002,
    "Ayrton Senna": 0.000, "Kimi Antonelli": 0.044, "Lewis Hamilton": 0.082,
    "Fernando Alonso": 0.096,
}
V2_REFERENCE_SPREAD_S_PER_GP = 0.199
V1_REFERENCE_SPREAD_S_PER_GP = 0.205

# R = réflexes. It is not a chrono coefficient and is never included below.
DRIVER_SCORES_V2 = {
    "Michael Schumacher": {"FP": 82, "FM": 82, "VR": 72, "VL": 76, "AP": 76, "AM": 72, "R": 65},
    "Alain Prost": {"FP": 75, "FM": 82, "VR": 78, "VL": 78, "AP": 72, "AM": 80, "R": 60},
    "Charles Leclerc": {"FP": 82, "FM": 68, "VR": 80, "VL": 74, "AP": 82, "AM": 69, "R": 70},
    "Ayrton Senna": {"FP": 82, "FM": 75, "VR": 82, "VL": 80, "AP": 75, "AM": 65, "R": 66},
    "Lewis Hamilton": {"FP": 78, "FM": 78, "VR": 78, "VL": 75, "AP": 72, "AM": 69, "R": 75},
    "Kimi Räikkönen": {"FP": 75, "FM": 78, "VR": 82, "VL": 74, "AP": 78, "AM": 75, "R": 63},
    "George Russell": {"FP": 75, "FM": 75, "VR": 78, "VL": 75, "AP": 75, "AM": 75, "R": 72},
    "Kimi Antonelli": {"FP": 70, "FM": 70, "VR": 75, "VL": 70, "AP": 82, "AM": 73, "R": 85},
    "Mika Häkkinen": {"FP": 82, "FM": 75, "VR": 80, "VL": 78, "AP": 75, "AM": 75, "R": 60},
    "Sebastian Vettel": {"FP": 75, "FM": 75, "VR": 75, "VL": 75, "AP": 78, "AM": 78, "R": 69},
    "Nelson Piquet": {"FP": 82, "FM": 78, "VR": 75, "VL": 78, "AP": 72, "AM": 75, "R": 65},
    "Jenson Button": {"FP": 75, "FM": 80, "VR": 78, "VL": 82, "AP": 70, "AM": 80, "R": 60},
    "Nigel Mansell": {"FP": 85, "FM": 68, "VR": 78, "VL": 72, "AP": 85, "AM": 67, "R": 70},
    "Damon Hill": {"FP": 75, "FM": 78, "VR": 75, "VL": 75, "AP": 75, "AM": 75, "R": 72},
    "Juan Pablo Montoya": {"FP": 85, "FM": 65, "VR": 75, "VL": 75, "AP": 85, "AM": 68, "R": 72},
    "Max Verstappen": {"FP": 80, "FM": 76, "VR": 80, "VL": 76, "AP": 80, "AM": 63, "R": 70},
    "Fernando Alonso": {"FP": 75, "FM": 78, "VR": 72, "VL": 74, "AP": 70, "AM": 74, "R": 82},
    "Lando Norris": {"FP": 75, "FM": 75, "VR": 78, "VL": 76, "AP": 76, "AM": 78, "R": 67},
}


def audit_driver_chronometric_v2_v304() -> dict[str, Any]:
    """Validate all recovered direct notes against the official 18-driver roster."""
    roster = load_official_roster_v114()
    roster_names = {row["driver"] for row in roster}
    score_names = set(DRIVER_SCORES_V2)
    if len(DRIVER_SCORES_V2) != 18 or score_names != roster_names:
        raise ValueError("V304 direct-score identities must match the exact official 18-driver roster")
    if tuple(COEFFICIENTS_V2) != CHRONO_TRAITS:
        raise ValueError("V304 V2 coefficient keys/order differ from the six chrono traits")
    for driver, scores in DRIVER_SCORES_V2.items():
        if set(scores) != {*CHRONO_TRAITS, "R"}:
            raise ValueError(f"V304 {driver}: expected six chrono notes plus separate R")
        if any(type(value) is not int or not 60 <= value <= 100 for value in scores.values()):
            raise ValueError(f"V304 {driver}: score outside integer range 60..100")
        if sum(scores.values()) != 525:
            raise ValueError(f"V304 {driver}: seven-note total must equal 525")
    if abs(sum(COEFFICIENTS_V2.values()) - 0.009) > 1e-12:
        raise ValueError("V304 V2 coefficients must sum to 0.009")
    return {
        "version": VERSION,
        "coefficient_version": COEFFICIENT_VERSION,
        "status": "user_selected_working_baseline_not_finally_frozen",
        "driver_count": len(DRIVER_SCORES_V2),
        "chrono_traits": list(CHRONO_TRAITS),
        "neutral_score": NEUTRAL_SCORE,
        "coefficient_unit": "seconds_per_point_per_event",
        "coefficient_sum": sum(COEFFICIENTS_V2.values()),
        "driver_score_total_each": 525,
        "driver_score_total_all": 9450,
        "historical_18x18_reference_driver_count": len(V2_REFERENCE_SEASON_AVERAGE_DELTAS_S),
        "historical_v2_spread_s_per_gp": V2_REFERENCE_SPREAD_S_PER_GP,
        "historical_v1_spread_s_per_gp": V1_REFERENCE_SPREAD_S_PER_GP,
        "historical_v2_spread_improvement_pct": (1 - V2_REFERENCE_SPREAD_S_PER_GP / V1_REFERENCE_SPREAD_S_PER_GP) * 100,
        "historical_benchmark_reproduced_by_isolated_calculator": False,
        "reflexes_separate": True,
    }


def calculate_driver_chrono_delta_v304(driver: str, event_count: int = 1) -> dict[str, Any]:
    """Return V2 trait contributions; negative seconds are gains, positive losses."""
    audit_driver_chronometric_v2_v304()
    if driver not in DRIVER_SCORES_V2:
        raise ValueError(f"V304 unknown official driver: {driver!r}")
    if type(event_count) is not int or event_count < 1:
        raise ValueError("V304 event_count must be a positive integer")
    scores = DRIVER_SCORES_V2[driver]
    contributions = {
        trait: (NEUTRAL_SCORE - scores[trait]) * COEFFICIENTS_V2[trait] * event_count
        for trait in CHRONO_TRAITS
    }
    return {
        "version": VERSION,
        "coefficient_version": COEFFICIENT_VERSION,
        "driver": driver,
        "event_count": event_count,
        "trait_contributions_s": contributions,
        "chrono_delta_s": sum(contributions.values()),
        "sign_convention": "negative_gain_positive_loss",
        "reflexes_used": False,
        "unit": "seconds",
    }


__all__ = [
    "VERSION", "COEFFICIENT_VERSION", "NEUTRAL_SCORE", "CHRONO_TRAITS",
    "COEFFICIENTS_V2", "DRIVER_SCORES_V2",
    "audit_driver_chronometric_v2_v304", "calculate_driver_chrono_delta_v304",
]
