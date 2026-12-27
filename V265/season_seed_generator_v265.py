"""V265 — deterministic, season-scoped Grand Prix random seeds."""
from __future__ import annotations

import hashlib
from typing import Any, Mapping

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

_MAX_SEED = (1 << 63) - 1


def build_season_seeds_v265(
    season_identity: Any,
    existing_seeds: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Return one stable seed per official GP; never replace a supplied seed."""
    if not isinstance(season_identity, str):
        raise ValueError("season_identity must be a non-empty string")
    identity = season_identity.strip()
    if not identity or len(identity) > 120:
        raise ValueError("season_identity must contain 1 to 120 non-space characters")
    if existing_seeds is None:
        existing_seeds = {}
    if not isinstance(existing_seeds, Mapping):
        raise ValueError("existing_seeds must be a mapping keyed by official GP")
    unknown = set(existing_seeds) - set(OFFICIAL_GPS)
    if unknown:
        raise ValueError(f"Unknown Grand Prix seed keys: {sorted(unknown)}")

    seeds = {}
    for gp in OFFICIAL_GPS:
        if gp in existing_seeds:
            supplied = existing_seeds[gp]
            if type(supplied) is not int or not 0 <= supplied <= _MAX_SEED:
                raise ValueError(f"Explicit seed for {gp} must be an integer in 0..{_MAX_SEED}")
            seeds[gp] = supplied
            continue
        token = f"F1-SEASON-SEED-V265\0{identity}\0{gp}".encode("utf-8")
        seeds[gp] = int.from_bytes(hashlib.sha256(token).digest()[:8], "big") & _MAX_SEED

    return {
        "schema_version": 1,
        "seed_version": "V265",
        "season_identity": identity,
        "grand_prix_count": len(OFFICIAL_GPS),
        "seeds": [
            {
                "gp": gp,
                "seed": seeds[gp],
                "source": "explicit_preserved" if gp in existing_seeds else "deterministic_generated",
            }
            for gp in OFFICIAL_GPS
        ],
        "deterministic": True,
        "sporting_rules_changed": False,
        "simulation_started": False,
    }


__all__ = ["build_season_seeds_v265"]
