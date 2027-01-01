"""V444 — Zandvoort provisional corridor for two-car duel QA only.

The historical FIA 2015 register lists a 10 m nominal width. Because this
predates the 2020/21 rebuild and is not station-local, it is deliberately
represented as an explicit QA assumption (5 m per side), never as measured
2021+ track edges or production track limits.
"""
from __future__ import annotations

from dataclasses import dataclass

from V393.track_frame_duel_geometry_v393 import TrackCentrelinePointV393, TrackGeometryV393
from V415.three_circuit_duel_adapter_v415 import load_v406_duel_candidate_v415

TOTAL_ASSUMED_WIDTH_M = 10.0
HALF_ASSUMED_WIDTH_M = TOTAL_ASSUMED_WIDTH_M / 2.0
QUALITY_STATUS = "provisional_10m_historical_reference_corridor_qa_only"
REFERENCE_YEAR = 2015


@dataclass(frozen=True)
class ZandvoortProvisionalCorridorV444:
    geometry: TrackGeometryV393
    total_assumed_width_m: float = TOTAL_ASSUMED_WIDTH_M
    quality_status: str = QUALITY_STATUS
    reference_year: int = REFERENCE_YEAR
    production_track_limits_certified: bool = False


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
    if len(points) < 50 or abs(source.circuit_length_m - 4255.0) > 40.0:
        raise ValueError("V444 Zandvoort centreline fails the current-layout sanity guard")
    return ZandvoortProvisionalCorridorV444(
        TrackGeometryV393(source.circuit_length_m, points)
    )


__all__ = [
    "QUALITY_STATUS",
    "ZandvoortProvisionalCorridorV444",
    "load_zandvoort_provisional_corridor_v444",
]
