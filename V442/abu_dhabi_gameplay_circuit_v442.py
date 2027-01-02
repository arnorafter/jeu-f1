"""V442 — selectable Abu Dhabi gameplay circuit profile.

Uses the current 2021+ Yas Marina OSM centreline and V437's explicitly
provisional uniform 12 m corridor. This is a playable QA/gameplay approximation,
not surveyed road-edge or official track-limit data.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
from pathlib import Path

from V223.f1_circuit_motion_profile_adapter_v223 import (
    CircuitMotionProfileV223, build_circuit_motion_profile_v223,
)
from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393,
)
from V161.f1_time_step_motion_engine_v161 import TrackProfileV161, TrackSpeedPointV161

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "V432" / "abu_dhabi_osm_centerline_v432.json"
OFFICIAL_LENGTH_M = 5281.0
RACE_DIRECTION = "ANTI_CLOCKWISE"
CORNER_COUNT = 16
DEFAULT_LAPS = 58
QUALITY_STATUS = "gameplay_locked_12m_uniform_corridor"


@dataclass(frozen=True)
class AbuDhabiGameplayCircuitV442:
    motion_profile: CircuitMotionProfileV223
    track_geometry: TrackGeometryV393
    official_length_m: float = OFFICIAL_LENGTH_M
    race_direction: str = RACE_DIRECTION
    f1_corner_count: int = CORNER_COUNT
    default_laps: int = DEFAULT_LAPS
    playable: bool = True
    quality_status: str = QUALITY_STATUS

    @property
    def gameplay_corridor_locked(self) -> bool:
        return self.quality_status.startswith("gameplay_locked_")

    @property
    def gameplay_usable(self) -> bool:
        return bool(self.track_geometry.points) and all(
            p.width_left_m is not None and p.width_right_m is not None
            for p in self.track_geometry.points
        )

    @property
    def production_track_limits_certified(self) -> bool:
        return False


def _project(point: list[float]) -> tuple[float, float]:
    lon, lat = point
    radius = 6371008.8
    lat0 = math.radians(24.47)
    return (
        (lon - 54.605) * math.pi / 180.0 * radius * math.cos(lat0),
        (lat - 24.47) * math.pi / 180.0 * radius,
    )


def _load_geometry() -> TrackGeometryV393:
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    source = payload["source"]
    if source["osm_relation_id"] != 11378665 or source["license"] != "ODbL 1.0":
        raise ValueError("V442 Abu Dhabi source identity mismatch")
    coordinates = source["coordinates_lon_lat"]
    if len(coordinates) != 351 or coordinates[0] != coordinates[-1]:
        raise ValueError("V442 Abu Dhabi centreline must be a closed 351-point loop")
    projected = [_project(point) for point in coordinates]
    cumulative = [0.0]
    for a, b in zip(projected, projected[1:]):
        cumulative.append(cumulative[-1] + math.hypot(b[0]-a[0], b[1]-a[1]))
    length = cumulative[-1]
    points = []
    segment = 1
    distance = 0.0
    while distance < length:
        while segment < len(cumulative)-1 and cumulative[segment] < distance:
            segment += 1
        span = cumulative[segment] - cumulative[segment-1]
        ratio = (distance-cumulative[segment-1]) / span
        a, b = projected[segment-1], projected[segment]
        x = a[0] + ratio*(b[0]-a[0])
        y = a[1] + ratio*(b[1]-a[1])
        points.append(TrackCentrelinePointV393(distance, x, y, 6.0, 6.0))
        distance += 10.0
    if len(points) < 500 or abs(length - 5296.915) > 0.1:
        raise ValueError("V442 Abu Dhabi centreline length or sampling mismatch")
    return TrackGeometryV393(length, tuple(points))


def load_abu_dhabi_gameplay_circuit_v442() -> AbuDhabiGameplayCircuitV442:
    """Return a playable Abu Dhabi profile with gameplay-assumption provenance."""
    motion = build_circuit_motion_profile_v223("Abu Dhabi")
    geometry = _load_geometry()
    # V132 carries an older Abu Dhabi centreline (+5.029% vs its reference).
    # Preserve its speed-category sequence while aligning station positions
    # uniformly to the current V432 centreline.
    scale = geometry.circuit_length_m / motion.track.length
    if not 0.94 < scale < 0.98:
        raise ValueError(f"V442 unexpected Abu Dhabi motion-profile scale {scale:.5f}")
    scaled_points = tuple(
        TrackSpeedPointV161(
            distance_m=point.distance_m * scale,
            speed_limit_kmh=point.speed_limit_kmh,
        )
        for point in motion.track.points
    )
    aligned_track = TrackProfileV161(geometry.circuit_length_m, scaled_points)
    motion = replace(
        motion,
        track=aligned_track,
        geometry_quality_note=(motion.geometry_quality_note or "") +
        " | V442 station positions uniformly rescaled to current V432 OSM centreline; "
        "speed categories remain provisional V130 references.",
    )
    if abs(motion.track.length - geometry.circuit_length_m) > 1e-6:
        raise ValueError("V442 Abu Dhabi motion/duel geometry length mismatch after alignment")
    return AbuDhabiGameplayCircuitV442(motion, geometry)


__all__ = ["AbuDhabiGameplayCircuitV442", "load_abu_dhabi_gameplay_circuit_v442"]
