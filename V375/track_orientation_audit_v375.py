"""V375 — explicit audit of source point order versus race direction.

Polygon winding is diagnostic only: it does NOT prove the direction of travel.
Race direction is trusted only when an explicit, evidence-backed orientation
record says whether source point order matches or opposes race direction.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Sequence

from track_geometry_v375 import TrackGeometryV375


SOURCE_ORDER_IS_RACE_DIRECTION = "SOURCE_ORDER_IS_RACE_DIRECTION"
SOURCE_ORDER_OPPOSES_RACE_DIRECTION = "SOURCE_ORDER_OPPOSES_RACE_DIRECTION"
UNVERIFIED = "UNVERIFIED"


@dataclass(frozen=True)
class OrientationRecordV375:
    status: str = UNVERIFIED
    evidence: str | None = None

    def validate(self) -> None:
        if self.status not in {
            SOURCE_ORDER_IS_RACE_DIRECTION,
            SOURCE_ORDER_OPPOSES_RACE_DIRECTION,
            UNVERIFIED,
        }:
            raise ValueError("V375 orientation status is not recognized")
        if self.status == UNVERIFIED:
            if self.evidence:
                raise ValueError("Unverified V375 orientation cannot claim evidence")
        elif not isinstance(self.evidence, str) or not self.evidence.strip():
            raise ValueError("Verified V375 orientation requires explicit evidence")


@dataclass(frozen=True)
class OrientationAuditV375:
    circuit: str
    signed_area_m2: float
    source_winding: str
    source_order_status: str
    race_direction_trusted: bool
    evidence: str | None


def signed_polygon_area_v375(points_xy_m: Sequence[tuple[float, float]]) -> float:
    if len(points_xy_m) < 3:
        raise ValueError("V375 winding audit requires at least three points")
    if any(len(p) != 2 or not all(isfinite(float(v)) for v in p)
           for p in points_xy_m):
        raise ValueError("V375 winding audit requires finite XY pairs")
    area2 = 0.0
    for i, (x1, y1) in enumerate(points_xy_m):
        x2, y2 = points_xy_m[(i + 1) % len(points_xy_m)]
        area2 += x1 * y2 - x2 * y1
    return area2 / 2.0


def audit_orientation_v375(
    geometry: TrackGeometryV375,
    record: OrientationRecordV375 | None = None,
) -> OrientationAuditV375:
    record = record or OrientationRecordV375()
    record.validate()
    area = signed_polygon_area_v375(geometry.points_xy_m)
    if abs(area) <= 1e-6:
        raise ValueError(f"V375 {geometry.circuit}: degenerate polygon winding")
    winding = "COUNTERCLOCKWISE" if area > 0 else "CLOCKWISE"
    return OrientationAuditV375(
        circuit=geometry.circuit,
        signed_area_m2=area,
        source_winding=winding,
        source_order_status=record.status,
        race_direction_trusted=record.status != UNVERIFIED,
        evidence=record.evidence,
    )


def race_ordered_points_and_widths_v375(
    geometry: TrackGeometryV375,
    record: OrientationRecordV375,
    widths_lr_m: Sequence[tuple[float, float]] | None = None,
) -> tuple[tuple[tuple[float, float], ...], tuple[tuple[float, float], ...] | None]:
    """Return points and (left,right) widths in verified race-travel order.

    If source order is reversed, reverse point order and swap each left/right
    width pair. Never silently choose a direction for an unverified source.
    """
    record.validate()
    if record.status == UNVERIFIED:
        raise ValueError(
            f"V375 {geometry.circuit}: race direction unverified; left/right use is blocked"
        )
    if widths_lr_m is not None and len(widths_lr_m) != len(geometry.points_xy_m):
        raise ValueError("V375 width profile must align with centreline points")
    points = geometry.points_xy_m
    widths = tuple(widths_lr_m) if widths_lr_m is not None else None
    if record.status == SOURCE_ORDER_OPPOSES_RACE_DIRECTION:
        points = tuple(reversed(points))
        if widths is not None:
            widths = tuple((right, left) for left, right in reversed(widths))
    return points, widths


__all__ = [
    "SOURCE_ORDER_IS_RACE_DIRECTION", "SOURCE_ORDER_OPPOSES_RACE_DIRECTION",
    "UNVERIFIED", "OrientationRecordV375", "OrientationAuditV375",
    "signed_polygon_area_v375", "audit_orientation_v375",
    "race_ordered_points_and_widths_v375",
]
