"""V142 — structural quality audit of the imported TUMFTM centerlines.

Research/data-integrity utility only. It does not change production chronos,
vehicle coefficients, or sporting rules.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


def audit_tumftm_centerlines_v142(dataset_path: str | Path | None = None) -> dict[str, Any]:
    path = Path(dataset_path) if dataset_path else Path(__file__).resolve().parent.parent / "V141" / "tumftm_track_centerlines_v141.json"
    dataset = json.loads(path.read_text(encoding="utf-8"))
    tracks = dataset.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("centerline dataset must contain a non-empty tracks list")

    audited = []
    seen = set()
    for track in tracks:
        name = track.get("circuit")
        points = track.get("points")
        declared = track.get("point_count")
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("circuit names must be non-empty and unique")
        seen.add(name)
        if not isinstance(points, list) or len(points) < 3 or declared != len(points):
            raise ValueError(f"{name}: declared point_count must match at least three points")

        coordinates = []
        for point in points:
            if not isinstance(point, list) or len(point) != 2:
                raise ValueError(f"{name}: every point must contain x/y")
            x, y = point
            if isinstance(x, bool) or isinstance(y, bool):
                raise ValueError(f"{name}: coordinates must be finite numbers")
            if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
                raise ValueError(f"{name}: coordinates must be finite numbers")
            if not math.isfinite(float(x)) or not math.isfinite(float(y)):
                raise ValueError(f"{name}: coordinates must be finite numbers")
            coordinates.append((float(x), float(y)))

        lengths = [
            math.hypot(
                coordinates[(index + 1) % len(coordinates)][0] - point[0],
                coordinates[(index + 1) % len(coordinates)][1] - point[1],
            )
            for index, point in enumerate(coordinates)
        ]
        zero_segments = sum(length <= 0 for length in lengths)
        total_length = sum(lengths)
        if zero_segments or not math.isfinite(total_length) or total_length <= 0:
            raise ValueError(f"{name}: closed centerline contains a degenerate segment or length")

        audited.append({
            "circuit": name,
            "source_file": track.get("file"),
            "point_count": len(coordinates),
            "segment_count": len(lengths),
            "closed_length_m": round(total_length, 3),
            "min_segment_m": round(min(lengths), 3),
            "max_segment_m": round(max(lengths), 3),
            "zero_length_segments": zero_segments,
            "geometry_status": "structurally_valid",
        })

    return {
        "audit_version": "V142",
        "source": dataset.get("source"),
        "source_commit": dataset.get("source_commit"),
        "license": dataset.get("license"),
        "track_count": len(audited),
        "total_centerline_points": sum(row["point_count"] for row in audited),
        "all_closed_segments_valid": True,
        "tracks": audited,
        "scope": "geometry_integrity_only_not_gps_alignment_or_speed_calibration",
        "production_chronos_modified": False,
    }


__all__ = ["audit_tumftm_centerlines_v142"]
