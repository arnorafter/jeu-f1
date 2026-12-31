"""V375 — explicit audit of source point order versus race direction.

Polygon winding is diagnostic only: it does NOT prove the direction of travel.
Race direction is trusted only when an explicit, evidence-backed orientation
record says whether source point order matches or opposes race direction.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from math import isfinite
from pathlib import Path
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


def load_orientation_records_v375(path: str | Path) -> dict[str, OrientationRecordV375]:
    """Load the evidence-backed 18-GP orientation registry."""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = payload.get("tracks")
    if payload.get("version") != "V375" or payload.get("official_gp_count") != 18:
        raise ValueError("V375 orientation registry schema/calendar mismatch")
    if not isinstance(rows, list) or len(rows) != 18:
        raise ValueError("V375 orientation registry must contain exactly 18 circuits")
    result = {}
    for row in rows:
        gp = row.get("official_gp")
        direction = row.get("race_direction")
        status = row.get("source_order_status")
        evidence_url = row.get("evidence_url")
        if not isinstance(gp, str) or not gp.strip() or gp in result:
            raise ValueError("V375 orientation registry has an invalid or duplicate GP")
        if direction not in {"CLOCKWISE", "ANTI_CLOCKWISE"}:
            raise ValueError(f"V375 {gp}: race direction is missing or invalid")
        if row.get("race_direction_status") != "VERIFIED_F1DB":
            raise ValueError(f"V375 {gp}: race direction is not verified")
        expected_winding = "CLOCKWISE" if direction == "CLOCKWISE" else "COUNTERCLOCKWISE"
        if (row.get("source_winding_matches_direction") is not True
                or row.get("source_winding") != expected_winding):
            raise ValueError(f"V375 {gp}: source winding does not match race direction")
        if not isinstance(evidence_url, str) or not evidence_url.startswith("https://"):
            raise ValueError(f"V375 {gp}: evidence URL is required")
        record = OrientationRecordV375(status, f"F1DB:{direction}; {evidence_url}")
        record.validate()
        result[gp] = record
    if payload.get("verified_race_directions") != 18 or payload.get("unverified_race_directions") != 0:
        raise ValueError("V375 orientation registry summary counters are inconsistent")
    return result


__all__ = [
    "SOURCE_ORDER_IS_RACE_DIRECTION", "SOURCE_ORDER_OPPOSES_RACE_DIRECTION",
    "UNVERIFIED", "OrientationRecordV375", "OrientationAuditV375",
    "signed_polygon_area_v375", "audit_orientation_v375",
    "race_ordered_points_and_widths_v375", "load_orientation_records_v375",
]
