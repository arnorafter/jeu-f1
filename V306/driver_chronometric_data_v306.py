"""Validated six direct driver ratings and V4 coefficients.

Source of ratings: recovered 18 x 6 matrix from the project's 2026-12-28
conversation record (the user confirmed the six ratings as validated on
2026-12-29). Source of coefficients: V183/driver_score_traceability_v183.md
on branch v183-six-feature-definition-comparison.

This module deliberately does not convert ratings to lap-time deltas:
circuit exposure/normalization and the neutral baseline must be taken from
the validated calculation workbook before calculating official results.
"""
from __future__ import annotations

FEATURES = ("FP", "FM", "VR", "VL", "AP", "AM")

DRIVER_RATINGS = {
    "Michael Schumacher": (82, 82, 72, 76, 76, 72),
    "Alain Prost": (75, 82, 78, 78, 72, 80),
    "Charles Leclerc": (82, 68, 80, 74, 82, 69),
    "Ayrton Senna": (82, 75, 82, 80, 75, 65),
    "Lewis Hamilton": (78, 78, 78, 75, 72, 69),
    "Kimi Räikkönen": (75, 78, 82, 74, 78, 75),
    "George Russell": (75, 75, 78, 75, 75, 75),
    "Kimi Antonelli": (70, 70, 75, 70, 82, 73),
    "Mika Häkkinen": (82, 75, 80, 78, 75, 75),
    "Sebastian Vettel": (75, 75, 75, 75, 78, 78),
    "Nelson Piquet": (82, 78, 75, 78, 72, 75),
    "Jenson Button": (75, 80, 78, 82, 70, 80),
    "Nigel Mansell": (85, 68, 78, 72, 85, 67),
    "Damon Hill": (75, 78, 75, 75, 75, 75),
    "Juan Pablo Montoya": (85, 65, 75, 75, 85, 68),
    "Max Verstappen": (80, 76, 80, 76, 80, 63),
    "Fernando Alonso": (75, 78, 72, 74, 70, 74),
    "Lando Norris": (75, 75, 78, 76, 76, 78),
}

# Exact V4 coefficients documented in V183; do not tune or round.
V4_COEFFICIENTS = {
    "FP": 0.0001268812288339789,
    "FM": 0.0002399424392287812,
    "VR": 0.00007414772727272728,
    "VL": 0.0005163842518237808,
    "AP": 0.0003967187099746298,
    "AM": 0.0001288801883206473,
}

EXPECTED_DRIVERS = (
    "Michael Schumacher", "Alain Prost", "Charles Leclerc",
    "Ayrton Senna", "Lewis Hamilton", "Kimi Räikkönen",
    "George Russell", "Kimi Antonelli", "Mika Häkkinen",
    "Sebastian Vettel", "Nelson Piquet", "Jenson Button",
    "Nigel Mansell", "Damon Hill", "Juan Pablo Montoya",
    "Max Verstappen", "Fernando Alonso", "Lando Norris",
)


def validate_driver_ratings() -> None:
    """Raise ValueError unless the complete 18 x 6 matrix is well-formed."""
    if tuple(DRIVER_RATINGS) != EXPECTED_DRIVERS:
        raise ValueError("Driver roster or order differs from the validated roster")
    if set(V4_COEFFICIENTS) != set(FEATURES):
        raise ValueError("V4 coefficient keys do not match the six direct features")
    for driver, ratings in DRIVER_RATINGS.items():
        if len(ratings) != 6:
            raise ValueError(f"{driver}: expected exactly six direct ratings")
        if any(not isinstance(value, int) or not 60 <= value <= 100 for value in ratings):
            raise ValueError(f"{driver}: ratings must be integer values from 60 to 100")
    if any(value <= 0 for value in V4_COEFFICIENTS.values()):
        raise ValueError("V4 coefficients must be positive")


validate_driver_ratings()
