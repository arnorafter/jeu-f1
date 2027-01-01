"""V444 — Zandvoort locked 10 m gameplay-assumption corridor.

The historical FIA 2015 register lists a 10 m nominal width. Because this
predates the 2020/21 rebuild and is not station-local, it is deliberately
represented as an locked gameplay assumption (5 m per side), never as measured
2021+ track edges or production track limits.
"""
from __future__ import annotations

from dataclasses import dataclass

from V393.track_frame_duel_geometry_v393 import TrackCentrelinePointV393, TrackGeometryV393
from V415.three_circuit_duel_adapter_v415 import load_v406_duel_candidate_v415

TOTAL_ASSUMED_WIDTH_M = 10.0
HALF_ASSUMED_WIDTH_M = TOTAL_ASSUMED_WIDTH_M / 2.0
QUALITY_STATUS = "gameplay_locked_10m_uniform_assumption"
REFERENCE_YEAR = 2015
OFFICIAL_LENGTH_M = 4259.0
OFFICIAL_CORNER_COUNT = 14
OFFICIAL_DIRECTION = "CLOCKWISE"
DEFAULT_LAPS = 72


@dataclass(frozen=True)
class ZandvoortProvisionalCorridorV444:
    geometry: TrackGeometryV393
    total_assumed_width_m: float = TOTAL_ASSUMED_WIDTH_M
    quality_status: str = QUALITY_STATUS
    reference_year: int = REFERENCE_YEAR
    official_length_m: float = OFFICIAL_LENGTH_M
    corner_count: int = OFFICIAL_CORNER_COUNT
    direction: str = OFFICIAL_DIRECTION
    default_laps: int = DEFAULT_LAPS
    source_length_difference_m: float = 0.0
    production_track_limits_certified: bool = False

    @property
    def gameplay_corridor_locked(self) -> bool:
        return self.quality_status.startswith("gameplay_locked_")

    @property
    def gameplay_usable(self) -> bool:
        return bool(self.geometry.points) and all(
            p.width_left_m is not None and p.width_right_m is not None
            for p in self.geometry.points
        )


def load_zandvoort_provisional_corridor_v444() -> ZandvoortProvisionalCorridorV444:
    """Attach the historical 10 m reference as a visibly provisional QA corridor."""
    source = load_v406_duel_candidate_v415("Zandvoort")
    points = tuple(
        TrackCentrelinePointV393(
            point.distance_m, point.x_m, point.y_m,
            HALF_ASSUMED_WIDTH_M, HALF_ASSUMED_WIDTH_M,
        )
        for point in source.points
    )
    difference = abs(source.circuit_length_m - OFFICIAL_LENGTH_M)
    if len(points) != 118 or difference > 5.0:
        raise ValueError("V444 Zandvoort centreline fails the FIA 2021+ layout length/point guard")
    return ZandvoortProvisionalCorridorV444(
        TrackGeometryV393(source.circuit_length_m, points),
        source_length_difference_m=round(difference, 3),
    )


__all__ = [
    "DEFAULT_LAPS",
    "OFFICIAL_CORNER_COUNT",
    "OFFICIAL_DIRECTION",
    "OFFICIAL_LENGTH_M",
    "QUALITY_STATUS",
    "ZandvoortProvisionalCorridorV444",
    "load_zandvoort_provisional_corridor_v444",
]
