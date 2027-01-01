"""V454 — load only quality-approved track edges into the V393 geometry contract.

The source is V393's TUMFTM centreline dataset. Each point stores
(distance_m, x_m, y_m, width_right_m, width_left_m). This adapter preserves
source quality status and fails closed unless a circuit is explicitly marked
accepted_for_pilot. It does not promote unreviewed tracks or invent widths.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393,
    TrackGeometryV393,
)

DATA_PATH = Path(__file__).resolve().parents[1] / "V393" / "track_data" / "tumftm_centerlines_v393.json"
APPROVED_STATUS = "accepted_for_pilot"


def load_track_geometry_v454(
    circuit: str,
    *,
    data_path: Path = DATA_PATH,
) -> tuple[TrackGeometryV393, dict[str, Any]]:
    """Return explicit centreline and left/right widths for a pilot-approved circuit."""
    payload = json.loads(data_path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("V454 unsupported V393 track-data schema")
    row = payload.get("circuits", {}).get(circuit)
    if not isinstance(row, dict):
        raise ValueError(f"V454 circuit geometry unavailable: {circuit}")
    status = row.get("quality_status")
    if status != APPROVED_STATUS:
        raise ValueError(
            f"V454 refuses {circuit}: geometry quality status is {status!r}, "
            f"required {APPROVED_STATUS!r}"
        )
    raw_points = row.get("points")
    if not isinstance(raw_points, list) or len(raw_points) < 3:
        raise ValueError(f"V454 {circuit}: at least three source points are required")
    points = []
    for index, raw in enumerate(raw_points):
        if not isinstance(raw, list) or len(raw) != 5:
            raise ValueError(f"V454 {circuit}: malformed source point #{index}")
        distance, x, y, width_right, width_left = raw
        points.append(TrackCentrelinePointV393(
            float(distance), float(x), float(y),
            float(width_right), float(width_left),
        ))
    geometry = TrackGeometryV393(
        circuit_length_m=float(row["circuit_length_m"]),
        points=tuple(points),
    )
    metadata = {
        "circuit": circuit,
        "quality_status": status,
        "quality_note": row.get("quality_note"),
        "source_file": row.get("source_file"),
        "source": payload.get("source"),
        "point_count": len(points),
        "track_widths_explicit": True,
        "provenance": "V393_TUMFTM_TRACK_CENTRELINE_AND_EDGE_WIDTHS",
    }
    return geometry, metadata


__all__ = ["load_track_geometry_v454", "APPROVED_STATUS"]
