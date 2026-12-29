"""V308 — categorical circuit exposure inventory from the 18-circuit portion reference.

Counts are portions, not measured distance or time. They are descriptive only;
they must not be used as numeric multipliers or as replacements for the V4
exposure/normalization workbook. Monaco historical is optional and excluded.
"""
from __future__ import annotations

PORTION_COUNTS_V308 = {
    "Monza": {
        "straight": 3,
        "braking": 3,
        "traction": 2,
        "transitions": 1
    },
    "Spa": {
        "braking": 4,
        "fast_corner": 4,
        "straight": 4,
        "transitions": 1
    },
    "Silverstone": {
        "straight": 9,
        "braking": 2,
        "slow_corner": 1,
        "fast_corner": 2
    },
    "Suzuka": {
        "straight": 3,
        "transitions": 1,
        "fast_corner": 2,
        "braking": 3,
        "traction": 1
    },
    "Barcelone-Catalunya": {
        "straight": 2,
        "transitions": 3,
        "braking": 3,
        "slow_corner": 1
    },
    "Imola": {
        "braking": 5,
        "transitions": 1,
        "fast_corner": 1,
        "straight": 2
    },
    "Zandvoort": {
        "braking": 3,
        "special_geometry": 2,
        "fast_corner": 2,
        "transitions": 1,
        "straight": 1
    },
    "Red Bull Ring": {
        "straight": 3,
        "special_geometry": 2,
        "braking": 2,
        "traction": 3,
        "fast_corner": 1
    },
    "Hockenheimring": {
        "straight": 4,
        "braking": 2,
        "transitions": 1,
        "slow_corner": 1
    },
    "Nürburgring": {
        "braking": 4,
        "special_geometry": 1,
        "fast_corner": 1,
        "transitions": 1,
        "straight": 1
    },
    "Canada – Gilles-Villeneuve": {
        "straight": 4,
        "transitions": 1,
        "braking": 4
    },
    "Bahreïn – Sakhir": {
        "straight": 3,
        "transitions": 3,
        "braking": 3
    },
    "Mexico – Hermanos Rodríguez": {
        "straight": 1,
        "traction": 5,
        "transitions": 1,
        "braking": 2
    },
    "Brésil – Interlagos": {
        "straight": 4,
        "fast_corner": 1,
        "transitions": 1,
        "braking": 2,
        "slow_corner": 1
    },
    "Abu Dhabi – Yas Marina": {
        "straight": 4,
        "transitions": 1,
        "braking": 2,
        "traction": 2
    },
    "Australie – Albert Park": {
        "braking": 2,
        "traction": 1,
        "transitions": 3,
        "fast_corner": 1,
        "straight": 1
    },
    "Chine – Shanghai": {
        "braking": 4,
        "special_geometry": 2,
        "transitions": 1,
        "straight": 1,
        "traction": 1
    },
    "États-Unis – Austin / COTA": {
        "special_geometry": 1,
        "slow_corner": 1,
        "transitions": 3,
        "braking": 2,
        "straight": 1,
        "fast_corner": 1,
        "traction": 1
    }
}

EXPECTED_CIRCUITS_V308 = tuple(PORTION_COUNTS_V308)

def validate_portion_counts_v308() -> None:
    if len(PORTION_COUNTS_V308) != 18:
        raise ValueError("Expected exactly 18 championship circuits")
    if "Monaco historique (optionnel)" in PORTION_COUNTS_V308:
        raise ValueError("Optional Monaco must not enter the 18-GP calendar")
    for circuit, counts in PORTION_COUNTS_V308.items():
        if not counts or any(not isinstance(n, int) or n < 0 for n in counts.values()):
            raise ValueError(f"{circuit}: invalid categorical portion counts")
        if sum(counts.values()) not in range(8, 15):
            raise ValueError(f"{circuit}: unexpected portion count")

validate_portion_counts_v308()
