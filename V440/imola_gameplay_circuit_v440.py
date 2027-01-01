"""V440 — selectable Imola gameplay circuit profile with a locked game corridor.

Composes the existing V223 lap-motion profile with V394's explicit provisional
9 m gameplay corridor. This is a playable approximation, not track-limit
certification; the official 2025 F1 length/direction metadata is retained.
"""
from __future__ import annotations

from dataclasses import dataclass

from V223.f1_circuit_motion_profile_adapter_v223 import (
    CircuitMotionProfileV223, build_circuit_motion_profile_v223,
)
from V394.track_geometry_loader_v394 import (
    LoadedTrackGeometryV394, load_track_geometry_v394,
)

IMOLA_OFFICIAL_LENGTH_M = 4909.0
IMOLA_RACE_DIRECTION = "ANTI_CLOCKWISE"
IMOLA_F1_CORNER_COUNT = 19
IMOLA_DEFAULT_LAPS = 63


@dataclass(frozen=True)
class ImolaGameplayCircuitV440:
    motion_profile: CircuitMotionProfileV223
    track_geometry: LoadedTrackGeometryV394
    official_length_m: float = IMOLA_OFFICIAL_LENGTH_M
    race_direction: str = IMOLA_RACE_DIRECTION
    f1_corner_count: int = IMOLA_F1_CORNER_COUNT
    default_laps: int = IMOLA_DEFAULT_LAPS
    playable: bool = True
    quality_status: str = "gameplay_locked_9m_uniform_corridor"

    @property
    def gameplay_corridor_locked(self) -> bool:
        return self.quality_status.startswith("gameplay_locked_")

    @property
    def gameplay_usable(self) -> bool:
        return bool(self.track_geometry.geometry.points) and all(
            p.width_left_m is not None and p.width_right_m is not None
            for p in self.track_geometry.geometry.points
        )

    @property
    def production_track_limits_certified(self) -> bool:
        return False


def load_imola_gameplay_circuit_v440() -> ImolaGameplayCircuitV440:
    """Return Imola's selectable game profile with its quality caveat explicit."""
    motion = build_circuit_motion_profile_v223("Imola")
    geometry = load_track_geometry_v394("Imola", allow_unvalidated=True)
    if abs(motion.track.length - geometry.geometry.circuit_length_m) > 25.0:
        raise ValueError("V440 Imola motion/duel geometry length mismatch")
    if len(geometry.geometry.points) < 20:
        raise ValueError("V440 Imola duel centreline is incomplete")
    return ImolaGameplayCircuitV440(motion, geometry)


__all__ = ["ImolaGameplayCircuitV440", "load_imola_gameplay_circuit_v440"]
