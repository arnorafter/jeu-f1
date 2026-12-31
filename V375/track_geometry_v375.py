"""V375 — track geometry and signed lateral projection.

Coordinates are metric XY points in circuit travel order. A centreline is
treated as a closed polyline. Signed lateral offset follows V374:
positive = right of travel direction, negative = left.
No track width or vehicle motion is fabricated by this module.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import json
from math import atan2, hypot, isfinite, pi
from pathlib import Path
from typing import Iterable, Sequence


class TurnDirectionV375(str, Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    STRAIGHT = "STRAIGHT"


@dataclass(frozen=True)
class TrackProjectionV375:
    circuit_distance_m: float
    lateral_offset_m: float
    projection_error_m: float
    segment_index: int


@dataclass(frozen=True)
class TrackGeometryV375:
    circuit: str
    points_xy_m: tuple[tuple[float, float], ...]
    cumulative_distances_m: tuple[float, ...]
    circuit_length_m: float
    provenance: str

    @classmethod
    def from_points(cls, circuit: str, points_xy_m: Iterable[Sequence[float]],
                    *, provenance: str = "EXPLICIT_TRACK_CENTERLINE") -> "TrackGeometryV375":
        if not isinstance(circuit, str) or not circuit.strip():
            raise ValueError("V375 requires a circuit name")
        raw = tuple(tuple(p) for p in points_xy_m)
        if len(raw) >= 2 and len(raw[-1]) == 2 and len(raw[0]) == 2 and raw[-1] == raw[0]:
            raw = raw[:-1]
        if len(raw) < 3 or any(len(p) != 2 for p in raw):
            raise ValueError("V375 centreline requires at least three XY pairs")
        points = tuple((float(p[0]), float(p[1])) for p in raw)
        if not all(isfinite(x) and isfinite(y) for x, y in points):
            raise ValueError("V375 centreline coordinates must be finite")
        if provenance not in {"EXPLICIT_TRACK_CENTERLINE", "TUMFTM_TRACK_DATABASE"}:
            raise ValueError("V375 centreline provenance is not recognized")
        cumulative = [0.0]
        for a, b in zip(points, points[1:]):
            length = hypot(b[0] - a[0], b[1] - a[1])
            if length <= 1e-8:
                raise ValueError("V375 centreline contains a zero-length segment")
            cumulative.append(cumulative[-1] + length)
        closing = hypot(points[0][0] - points[-1][0], points[0][1] - points[-1][1])
        if closing <= 1e-8:
            raise ValueError("V375 closed centreline has an invalid closing segment")
        total = cumulative[-1] + closing
        return cls(circuit.strip(), points, tuple(cumulative), total, provenance)

    @property
    def segment_count(self) -> int:
        return len(self.points_xy_m)

    def _segment(self, index: int):
        a = self.points_xy_m[index]
        b = self.points_xy_m[(index + 1) % len(self.points_xy_m)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        return a, dx, dy, hypot(dx, dy)

    def project_xy(self, x_m: float, y_m: float) -> TrackProjectionV375:
        if not isfinite(x_m) or not isfinite(y_m):
            raise ValueError("V375 XY sample must be finite")
        best = None
        for i in range(self.segment_count):
            (ax, ay), dx, dy, length = self._segment(i)
            q = max(0.0, min(1.0, ((x_m - ax) * dx + (y_m - ay) * dy) / (length * length)))
            px, py = ax + q * dx, ay + q * dy
            ex, ey = x_m - px, y_m - py
            error = hypot(ex, ey)
            # Right-positive signed offset: dot with the right-hand normal.
            signed = (ex * dy - ey * dx) / length
            distance = self.cumulative_distances_m[i] + q * length
            candidate = (error, distance, signed, i)
            if best is None or candidate[0] < best[0]:
                best = candidate
        error, distance, signed, index = best
        return TrackProjectionV375(distance % self.circuit_length_m, signed, error, index)

    def _point_and_tangent(self, distance_m: float):
        d = distance_m % self.circuit_length_m
        for i in range(self.segment_count):
            start = self.cumulative_distances_m[i]
            _, dx, dy, length = self._segment(i)
            if d <= start + length or i == self.segment_count - 1:
                q = max(0.0, min(1.0, (d - start) / length))
                return (self.points_xy_m[i][0] + q * dx,
                        self.points_xy_m[i][1] + q * dy), (dx / length, dy / length)
        raise RuntimeError("V375 could not resolve a point on the centreline")

    def turn_direction_at(self, distance_m: float, *, lookahead_m: float = 12.0,
                          straight_angle_rad: float = 0.02) -> TurnDirectionV375:
        if not all(isfinite(v) for v in (distance_m, lookahead_m, straight_angle_rad)):
            raise ValueError("V375 turn query values must be finite")
        if lookahead_m <= 0 or not 0 <= straight_angle_rad < pi:
            raise ValueError("V375 turn query limits are invalid")
        _, before = self._point_and_tangent(distance_m - lookahead_m)
        _, after = self._point_and_tangent(distance_m + lookahead_m)
        cross = before[0] * after[1] - before[1] * after[0]
        dot = before[0] * after[0] + before[1] * after[1]
        angle = atan2(cross, dot)
        if abs(angle) <= straight_angle_rad:
            return TurnDirectionV375.STRAIGHT
        return TurnDirectionV375.LEFT if angle > 0 else TurnDirectionV375.RIGHT


def load_tumftm_centerlines_v375(path: str | Path) -> dict[str, TrackGeometryV375]:
    """Load the 12-track V141 TUMFTM centreline catalogue without renaming it."""
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    if payload.get("source") != "TUMFTM/racetrack-database":
        raise ValueError("V375 expected the attributed TUMFTM track database")
    tracks = payload.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("V375 centreline catalogue is empty")
    result = {}
    for item in tracks:
        name = item.get("circuit")
        if name in result:
            raise ValueError("V375 centreline catalogue contains duplicate circuit names")
        geometry = TrackGeometryV375.from_points(
            name, item.get("points", ()), provenance="TUMFTM_TRACK_DATABASE"
        )
        if item.get("point_count") != len(geometry.points_xy_m):
            raise ValueError(f"V375 point count mismatch for {name}")
        result[name] = geometry
    if payload.get("track_count") != len(result):
        raise ValueError("V375 declared track count does not match loaded tracks")
    return result


def audit_circuit_coverage_v375(official_circuits: Sequence[str],
                                available_centerlines: Iterable[str]) -> dict:
    """Exact-name audit only; aliases require explicit human validation."""
    official = tuple(official_circuits)
    available = set(available_centerlines)
    if len(official) != len(set(official)) or any(not x.strip() for x in official):
        raise ValueError("V375 official circuit list must contain unique nonblank names")
    matched = [name for name in official if name in available]
    missing = [name for name in official if name not in available]
    return {"official_count": len(official), "centerline_count": len(available),
            "exact_name_matches": matched, "missing_or_alias_review_required": missing}


__all__ = ["TurnDirectionV375", "TrackProjectionV375", "TrackGeometryV375",
           "load_tumftm_centerlines_v375", "audit_circuit_coverage_v375"]
