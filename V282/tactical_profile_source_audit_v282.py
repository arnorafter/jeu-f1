"""V282 — inspect the authoritative tactical rating in pinned V51 profiles."""
from __future__ import annotations

from dataclasses import fields
from typing import Any

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116


def inspect_tactical_rating_source_v282() -> dict[str, Any]:
    """Return field names and coverage only; never rewrite or infer driver ratings."""
    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise AssertionError("V282 requires the official 18-driver profile set")
    names = tuple(item.name for item in fields(type(profiles[0])))
    candidates = tuple(name for name in names if "tact" in name.lower())
    if any(tuple(item.name for item in fields(type(profile))) != names for profile in profiles):
        raise AssertionError("V282 driver profile schema differs within the official roster")
    return {
        "version": "V282",
        "driver_count": len(profiles),
        "profile_fields": names,
        "tactical_field_candidates": candidates,
        "rating_values": {
            name: tuple(getattr(profile, name) for profile in profiles)
            for name in candidates
        },
        "source": "pinned f1_driver_ai_v51.py / V53 official roster loaded by V116",
        "ratings_modified": False,
    }


__all__ = ["inspect_tactical_rating_source_v282"]

import math


def tactic_fuel_multiplier_v282(tactical_rating: Any) -> float:
    """Apply the validated ±1% per rating point around the neutral score 75."""
    if type(tactical_rating) is not int or not 60 <= tactical_rating <= 100:
        raise ValueError("V282 tactical rating must be an integer from 60 to 100")
    return 1.0 + (75 - tactical_rating) / 100.0


def adjusted_fuel_burn_v282(base_burn_kg: Any, tactical_rating: Any) -> float:
    """Scale a positive finite base burn without mutating its source physics config."""
    if (isinstance(base_burn_kg, bool)
            or not isinstance(base_burn_kg, (int, float))
            or not math.isfinite(base_burn_kg) or base_burn_kg <= 0):
        raise ValueError("V282 base fuel burn must be positive and finite")
    return float(base_burn_kg) * tactic_fuel_multiplier_v282(tactical_rating)
