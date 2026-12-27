"""V273 — deterministic technical seeds for the approved 18-GP calendar.

Seeds are reproducibility metadata only. They do not encode sporting decisions,
race settings, weather, incidents, tyre strategy, or driver performance.
"""
from __future__ import annotations

import hashlib
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


def generate_season_seeds_v273(payload: Any) -> dict[str, Any]:
    """Generate one stable seed per GP; preserve explicitly supplied seeds."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("Unsupported season seed schema")
    season_name = payload.get("season_name")
    if not isinstance(season_name, str) or not season_name.strip():
        raise ValueError("season_name must be a non-empty string")
    season_name = season_name.strip()
    if len(season_name) > 120:
        raise ValueError("season_name must contain at most 120 characters")

    supplied = payload.get("seeds", {})
    if not isinstance(supplied, dict):
        raise ValueError("seeds must be an object keyed by official Grand Prix name")
    unknown = set(supplied) - set(OFFICIAL_GPS)
    if unknown:
        raise ValueError(f"Unknown Grand Prix seed keys: {sorted(unknown)}")
    for gp, seed in supplied.items():
        if type(seed) is not int:
            raise ValueError(f"Seed for {gp} must be an integer")

    rounds = []
    for gp in OFFICIAL_GPS:
        if gp in supplied:
            seed = supplied[gp]
            source = "explicit"
        else:
            material = f"F1-SEASON-SEED-V273\\0{season_name}\\0{gp}".encode("utf-8")
            seed = int.from_bytes(hashlib.sha256(material).digest()[:8], "big")
            source = "generated_deterministically"
        rounds.append({"gp": gp, "seed": seed, "source": source})

    return {
        "schema_version": 1,
        "generator_version": "V273",
        "season_name": season_name,
        "grand_prix_count": len(rounds),
        "seeds": rounds,
        "reproducible": True,
        "sporting_parameters_changed": False,
    }


__all__ = ["generate_season_seeds_v273"]
