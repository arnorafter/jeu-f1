"""V444 — registry for the gameplay circuit profiles already available.

This adapter exposes the existing Abu Dhabi and Imola profiles through one
stable selector contract. It does not alter their geometry, lap data, or
provisional corridor status, and it refuses circuits without a loaded profile.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from V393.track_frame_duel_geometry_v393 import TrackGeometryV393
from V440.imola_gameplay_circuit_v440 import load_imola_gameplay_circuit_v440
from V442.abu_dhabi_gameplay_circuit_v442 import load_abu_dhabi_gameplay_circuit_v442

SUPPORTED_GAMEPLAY_CIRCUITS_V444 = ("Abu Dhabi", "Imola")


@dataclass(frozen=True)
class GameplayCircuitProfileV444:
    name: str
    motion_profile: object
    track_geometry: TrackGeometryV393
    official_length_m: float
    race_direction: str
    f1_corner_count: int
    default_laps: int
    playable: bool
    quality_status: str


def available_gameplay_circuits_v444() -> tuple[str, ...]:
    """Return only profiles backed by an implemented gameplay adapter."""
    return SUPPORTED_GAMEPLAY_CIRCUITS_V444


def load_gameplay_circuit_v444(name: str) -> GameplayCircuitProfileV444:
    """Load a known gameplay profile without fabricating a fallback circuit."""
    normalized = " ".join(name.strip().split()).casefold()
    if normalized == "abu dhabi":
        source = load_abu_dhabi_gameplay_circuit_v442()
        geometry = source.track_geometry
    elif normalized == "imola":
        source = load_imola_gameplay_circuit_v440()
        geometry = source.track_geometry.geometry
    else:
        raise ValueError(
            f"V444 has no playable gameplay profile for {name!r}; "
            f"available: {', '.join(SUPPORTED_GAMEPLAY_CIRCUITS_V444)}"
        )
    return GameplayCircuitProfileV444(
        name=source.motion_profile.gp,
        motion_profile=source.motion_profile,
        track_geometry=geometry,
        official_length_m=source.official_length_m,
        race_direction=source.race_direction,
        f1_corner_count=source.f1_corner_count,
        default_laps=source.default_laps,
        playable=source.playable,
        quality_status=source.quality_status,
    )


__all__ = [
    "GameplayCircuitProfileV444",
    "SUPPORTED_GAMEPLAY_CIRCUITS_V444",
    "available_gameplay_circuits_v444",
    "load_gameplay_circuit_v444",
]
