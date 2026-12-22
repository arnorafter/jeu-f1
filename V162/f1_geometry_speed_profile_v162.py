"""V162 — derive conservative longitudinal speed envelopes from circuit geometry.

The output is a MODELLED_GEOMETRY_NOT_EMPIRICAL profile. It uses centerline
curvature and an explicitly supplied lateral-acceleration ceiling; it does not
claim to reproduce observed F1 speeds or calibrated vehicle performance.
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


@dataclass(frozen=True)
class SpeedProfilePointV162:
    distance_m: float
    speed_limit_kmh: float
    curvature_per_m: float


def _curvature(a: tuple[float, float], b: tuple[float, float],
               c: tuple[float, float]) -> float:
    ab = math.hypot(b[0] - a[0], b[1] - a[1])
    bc = math.hypot(c[0] - b[0], c[1] - b[1])
    ca = math.hypot(a[0] - c[0], a[1] - c[1])
    if min(ab, bc, ca) <= 1e-9:
        raise ValueError("Centerline contains duplicate or degenerate adjacent points")
    twice_area = abs((b[0]-a[0])*(c[1]-a[1]) -
                     (b[1]-a[1])*(c[0]-a[0]))
    area = twice_area * 0.5
    return (4.0 * area / (ab * bc * ca)) if area > 1e-12 else 0.0


def derive_speed_profile_v162(
    points_xy: Sequence[Sequence[float]],
    *,
    max_lateral_accel_mps2: float,
    max_speed_kmh: float,
    smoothing_radius_points: int = 2,
) -> tuple[float, tuple[SpeedProfilePointV162, ...]]:
    """Return closed-loop length and curvature-limited speed points.

    v = sqrt(a_lat / |curvature|). A local minimum filter makes the envelope
    conservative around sampled corners. Both physical limits are explicit
    caller inputs; neither is inferred from the geometry.
    """
    if not math.isfinite(max_lateral_accel_mps2) or max_lateral_accel_mps2 <= 0:
        raise ValueError("Lateral acceleration ceiling must be positive and finite")
    if not math.isfinite(max_speed_kmh) or max_speed_kmh <= 0:
        raise ValueError("Maximum speed must be positive and finite")
    if not isinstance(smoothing_radius_points, int) or smoothing_radius_points < 0:
        raise ValueError("Smoothing radius must be a non-negative integer")
    if len(points_xy) < 3:
        raise ValueError("A closed centerline requires at least three points")

    coords: list[tuple[float, float]] = []
    for p in points_xy:
        if len(p) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float))
                              or not math.isfinite(float(v)) for v in p):
            raise ValueError("Every centerline point must contain two finite coordinates")
        coords.append((float(p[0]), float(p[1])))

    segments = [math.hypot(coords[(i+1) % len(coords)][0]-p[0],
                           coords[(i+1) % len(coords)][1]-p[1])
                for i, p in enumerate(coords)]
    if any(s <= 1e-6 for s in segments):
        raise ValueError("Centerline contains a zero-length segment")
    length = sum(segments)
    if not math.isfinite(length) or length <= 0:
        raise ValueError("Centerline length must be positive")

    curvatures = [
        _curvature(coords[(i-1) % len(coords)], coords[i],
                   coords[(i+1) % len(coords)])
        for i in range(len(coords))
    ]
    raw_limits = [
        min(max_speed_kmh / 3.6,
            math.sqrt(max_lateral_accel_mps2 / k) if k > 1e-10 else max_speed_kmh / 3.6)
        for k in curvatures
    ]
    limits = []
    n = len(raw_limits)
    for i in range(n):
        local = [raw_limits[(i + offset) % n]
                 for offset in range(-smoothing_radius_points,
                                     smoothing_radius_points + 1)]
        limits.append(min(local) * 3.6)

    result = []
    distance = 0.0
    for i, (limit, curvature) in enumerate(zip(limits, curvatures)):
        result.append(SpeedProfilePointV162(
            round(distance, 6), round(limit, 6), round(curvature, 9)))
        distance += segments[i]
    if result[0].distance_m != 0 or len({p.distance_m for p in result}) != n:
        raise ValueError("Derived profile has invalid distance coordinates")
    return round(length, 6), tuple(result)


def build_dataset_profiles_v162(
    dataset: dict[str, Any], *, max_lateral_accel_mps2: float,
    max_speed_kmh: float, smoothing_radius_points: int = 2,
) -> dict[str, Any]:
    tracks = dataset.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("Centerline dataset must contain a non-empty tracks list")
    names = set()
    output = []
    for track in tracks:
        name = track.get("circuit")
        points = track.get("points")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Circuit names must be non-empty and unique")
        names.add(name)
        if track.get("point_count") != len(points or []):
            raise ValueError(f"{name}: point_count does not match points")
        length, profile = derive_speed_profile_v162(
            points, max_lateral_accel_mps2=max_lateral_accel_mps2,
            max_speed_kmh=max_speed_kmh,
            smoothing_radius_points=smoothing_radius_points)
        output.append({
            "circuit": name, "source_file": track.get("file"),
            "circuit_length_m": length, "point_count": len(profile),
            "speed_points": [
                {"distance_m": p.distance_m, "speed_limit_kmh": p.speed_limit_kmh,
                 "curvature_per_m": p.curvature_per_m} for p in profile
            ],
        })
    return {
        "schema_version": 1, "generator": "V162",
        "source": dataset.get("source"),
        "source_commit": dataset.get("source_commit"),
        "license": dataset.get("license"),
        "provenance": "MODELLED_GEOMETRY_NOT_EMPIRICAL",
        "method": "v=sqrt(a_lat/curvature), capped by explicit max_speed_kmh; "
                  "local-minimum smoothing; no telemetry-derived calibration",
        "parameters": {
            "max_lateral_accel_mps2": max_lateral_accel_mps2,
            "max_speed_kmh": max_speed_kmh,
            "smoothing_radius_points": smoothing_radius_points,
        },
        "track_count": len(output), "tracks": output,
        "limitations": [
            "No empirical speed telemetry is used.",
            "Lateral acceleration and maximum speed are supplied modelling assumptions.",
            "Centerline curvature is geometric and does not model banking, camber, grip, "
            "tyres, weather, traffic, DRS, or vehicle setup.",
            "Profiles are inputs for controlled simulation experiments, not validated "
            "F1 circuit speed limits.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("centerlines", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lateral-accel", type=float, required=True,
                        help="Explicit modelling ceiling in m/s²")
    parser.add_argument("--max-speed", type=float, required=True,
                        help="Explicit modelling cap in km/h")
    parser.add_argument("--smoothing-radius", type=int, default=2)
    args = parser.parse_args()
    source = json.loads(args.centerlines.read_text(encoding="utf-8"))
    result = build_dataset_profiles_v162(
        source, max_lateral_accel_mps2=args.lateral_accel,
        max_speed_kmh=args.max_speed,
        smoothing_radius_points=args.smoothing_radius)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()


__all__ = ["SpeedProfilePointV162", "derive_speed_profile_v162",
           "build_dataset_profiles_v162"]
