"""V116 — connect official driver profiles and simplified tracks to V40/V51 models."""
from __future__ import annotations

from collections import Counter
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115


def load_driver_profiles_v116() -> tuple[Any, ...]:
    """Build the engine's V51 profile objects from the exact V53 roster rows."""
    from f1_driver_ai_v51 import DriverProfileV51

    rows = load_official_roster_v114()
    profiles = tuple(DriverProfileV51.from_mapping(row) for row in rows)
    for profile in profiles:
        profile.validate()
    if len(profiles) != 18:
        raise ValueError("V116 requires 18 official V51 driver profiles")
    counts = Counter(profile.team for profile in profiles)
    if set(counts) != set(OFFICIAL_TEAMS) or any(counts[team] != 3 for team in OFFICIAL_TEAMS):
        raise ValueError("V116 driver profiles must contain three drivers per validated team")
    return profiles


def build_simplified_circuit_profile_v116(gp: str) -> Any:
    """Create a V40 circuit profile using measured geometry and neutral defaults.

    Neutral V40 factors are explicit simplifications, not measured circuit data.
    """
    from f1_race_physics_v40 import CircuitProfile

    circuits = {item["gp"]: item for item in load_simplified_circuit_geometry_v115()}
    if gp not in circuits:
        raise ValueError(f"V116 unknown GP: {gp!r}")
    item = circuits[gp]
    return CircuitProfile(
        name=item["venue"],
        lap_distance_km=item["lap_length_km"],
        abrasion_index=1.0,
        lateral_energy_index=1.0,
        traction_index=1.0,
        braking_index=1.0,
        engine_load_index=1.0,
        reference_track_temp_c=30.0,
    )


def build_all_simplified_circuit_profiles_v116() -> tuple[Any, ...]:
    return tuple(
        build_simplified_circuit_profile_v116(item["gp"])
        for item in load_simplified_circuit_geometry_v115()
    )


__all__ = [
    "load_driver_profiles_v116",
    "build_simplified_circuit_profile_v116",
    "build_all_simplified_circuit_profiles_v116",
]
