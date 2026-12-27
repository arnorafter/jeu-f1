"""V266 — attach the V265 season seed manifest to explicit V117 round inputs.

This adapter supplies only the technical seed field. All sporting/race inputs
remain explicit and unchanged; it never starts a simulation.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


def attach_round_seeds_v266(season_payload: Any, seed_manifest: Any) -> dict[str, Any]:
    """Return a copied V117 payload with validated manifest seeds attached."""
    if not isinstance(season_payload, dict) or season_payload.get("schema_version") != 1:
        raise ValueError("V266 requires a V117 season payload with schema_version 1")
    if not isinstance(seed_manifest, dict) or seed_manifest.get("schema_version") != 1:
        raise ValueError("V266 requires a V265 seed manifest with schema_version 1")
    manifest_rounds = seed_manifest.get("rounds")
    if not isinstance(manifest_rounds, list) or len(manifest_rounds) != len(OFFICIAL_GPS):
        raise ValueError("V266 seed manifest must contain exactly 18 rounds")
    if seed_manifest.get("grand_prix_count") != len(OFFICIAL_GPS):
        raise ValueError("V266 seed manifest grand_prix_count must be 18")

    seeds: dict[str, int] = {}
    for expected_gp, row in zip(OFFICIAL_GPS, manifest_rounds):
        if not isinstance(row, dict) or row.get("gp") != expected_gp:
            raise ValueError(f"V266 seed manifest order mismatch; expected {expected_gp!r}")
        seed = row.get("seed")
        if type(seed) is not int:
            raise ValueError(f"V266 {expected_gp} seed must be an integer")
        seeds[expected_gp] = seed

    rounds = season_payload.get("rounds")
    if not isinstance(rounds, list) or len(rounds) != len(OFFICIAL_GPS):
        raise ValueError("V266 V117 payload must contain exactly 18 rounds")

    result = deepcopy(season_payload)
    for expected_gp, item in zip(OFFICIAL_GPS, result["rounds"]):
        if not isinstance(item, dict) or item.get("gp") != expected_gp:
            raise ValueError(f"V266 V117 round order mismatch; expected {expected_gp!r}")
        manifest_seed = seeds[expected_gp]
        if "seed" in item and (type(item["seed"]) is not int or item["seed"] != manifest_seed):
            raise ValueError(f"V266 explicit V117 seed conflicts with manifest for {expected_gp}")
        item["seed"] = manifest_seed
    return result


__all__ = ["attach_round_seeds_v266"]
