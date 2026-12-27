"""V265 — reproducible, season-scoped seeds for the validated 18-GP calendar.

Seeds are technical reproducibility inputs, not sporting parameters. Explicit
caller-supplied seeds are preserved exactly; only missing seeds are generated.
"""
from __future__ import annotations

import hashlib
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


def build_round_seeds_v265(season_name: Any, supplied_seeds: Any = None) -> dict[str, Any]:
    """Return one deterministic seed per official GP, preserving supplied values."""
    if not isinstance(season_name, str) or not season_name.strip() or len(season_name.strip()) > 60:
        raise ValueError("season_name must contain 1 to 60 characters")
    name = season_name.strip()
    if supplied_seeds is None:
        supplied_seeds = {}
    if not isinstance(supplied_seeds, dict):
        raise ValueError("supplied_seeds must be an object keyed by official Grand Prix")
    unknown = set(supplied_seeds) - set(OFFICIAL_GPS)
    if unknown:
        raise ValueError(f"Unknown Grand Prix seed keys: {sorted(unknown)!r}")
    for gp, seed in supplied_seeds.items():
        if not isinstance(gp, str) or type(seed) is not int:
            raise ValueError("Each supplied Grand Prix seed must be an integer")

    rounds = []
    used_generated: set[int] = set()
    generated_count = 0
    preserved_count = 0
    for gp in OFFICIAL_GPS:
        if gp in supplied_seeds:
            seed = supplied_seeds[gp]
            origin = "caller_supplied"
            preserved_count += 1
        else:
            counter = 0
            while True:
                material = f"F1-SEASON-SEED-V265\0{name}\0{gp}\0{counter}".encode("utf-8")
                seed = int.from_bytes(hashlib.sha256(material).digest()[:4], "big") & 0x7FFFFFFF
                if seed not in used_generated and seed not in supplied_seeds.values():
                    break
                counter += 1
            used_generated.add(seed)
            origin = "generated_sha256"
            generated_count += 1
        rounds.append({"gp": gp, "seed": seed, "seed_origin": origin})

    return {
        "schema_version": 1,
        "season_name": name,
        "seed_algorithm": "sha256-season-name-grand-prix-v1",
        "grand_prix_count": len(rounds),
        "generated_count": generated_count,
        "preserved_count": preserved_count,
        "rounds": rounds,
        "simulation_started": False,
    }


__all__ = ["build_round_seeds_v265"]
