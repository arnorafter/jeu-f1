"""V357 — structural audit of the versioned TUMFTM track centerlines.

This module verifies source integrity only. It does not derive race speeds,
Safety Car pace, incident probabilities, or calibrated circuit measurements.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


def audit_centerline_dataset_v357(dataset: dict[str, Any]) -> dict[str, Any]:
    tracks = dataset.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("Centerline dataset must contain a non-empty tracks list")
    declared_count = dataset.get("track_count")
    if declared_count != len(tracks):
        raise ValueError("Declared track_count does not match tracks")

    names: set[str] = set()
    reports = []
    for track in tracks:
        name = track.get("circuit")
        points = track.get("points")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Circuit names must be non-empty and unique")
        names.add(name)
        if not isinstance(points, list) or len(points) < 3:
            raise ValueError(f"{name}: at least three centerline points are required")
        if track.get("point_count") != len(points):
            raise ValueError(f"{name}: point_count does not match points")

        coords: list[tuple[float, float]] = []
        for point in points:
            if (not isinstance(point, (list, tuple)) or len(point) != 2
                    or any(isinstance(v, bool) or not isinstance(v, (int, float))
                           or not math.isfinite(float(v)) for v in point)):
                raise ValueError(f"{name}: every point must contain two finite coordinates")
            coords.append((float(point[0]), float(point[1])))

        segments = [
            math.hypot(coords[(i + 1) % len(coords)][0] - x,
                       coords[(i + 1) % len(coords)][1] - y)
            for i, (x, y) in enumerate(coords)
        ]
        if any(length <= 1e-6 for length in segments):
            raise ValueError(f"{name}: zero-length centerline segment")
        polyline_length = sum(segments)
        reports.append({
            "circuit": name,
            "source_file": track.get("file"),
            "point_count": len(points),
            "polyline_length_m": round(polyline_length, 3),
            "coordinate_unit": "metres_as_declared_by_source",
        })

    return {
        "schema_version": 1,
        "audit": "V357_TRACK_GEOMETRY_SOURCE_INTEGRITY",
        "source": dataset.get("source"),
        "source_commit": dataset.get("source_commit"),
        "license": dataset.get("license"),
        "declared_track_count": declared_count,
        "validated_track_count": len(reports),
        "tracks": reports,
        "limitations": [
            "Structural integrity does not certify surveyed track accuracy.",
            "The centerlines are not vehicle telemetry or Safety Car positions.",
            "Polyline length is a computed source-geometry diagnostic, not a replacement for V115 calibration.",
            "No speed, acceleration, grip, race rule, or Safety Car behavior is inferred.",
        ],
    }


def audit_centerline_file_v357(path: str | Path) -> dict[str, Any]:
    dataset = json.loads(Path(path).read_text(encoding="utf-8"))
    return audit_centerline_dataset_v357(dataset)


__all__ = ["audit_centerline_dataset_v357", "audit_centerline_file_v357"]
