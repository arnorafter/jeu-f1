"""V394 — fail-closed loader for pinned circuit centreline data.

The source pack contains 17 circuits from a pinned TUMFTM snapshot. V136's
existing audit accepts Austin and Monza for pilot use, rejects Abu Dhabi, and
does not approve the other tracks. Imola is absent. Default loading therefore
allows only the two pilot-accepted geometries; unaudited tracks require an
explicit research-only opt-in and rejected/missing tracks remain unavailable.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from math import isfinite
from typing import Any

from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393,
)
from V396.full_calendar_track_geometry_v396 import load_track_geometry_v396

DATA_PATH = Path(__file__).resolve().parents[1] / "V393" / "track_data" / "tumftm_centerlines_v393.json"
SOURCE_COMMIT = "e59595d1f3573b30d1ded6a08984935b957688e0"


@dataclass(frozen=True)
class LoadedTrackGeometryV394:
    circuit_name: str
    geometry: TrackGeometryV393
    width_right_m_by_point: tuple[float, ...]
    width_left_m_by_point: tuple[float, ...]
    quality_status: str
    quality_note: str
    source_file: str
    source_commit: str = SOURCE_COMMIT


def _load_payload_v394(path: Path = DATA_PATH) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("V394 unsupported track-geometry data schema")
    source = payload.get("source", {})
    if source.get("commit") != SOURCE_COMMIT:
        raise ValueError("V394 track-geometry source commit does not match the pinned audit")
    circuits = payload.get("circuits")
    if not isinstance(circuits, dict):
        raise ValueError("V394 track-geometry circuit inventory is missing")
    return payload


def list_track_geometry_quality_v394() -> tuple[dict[str, str], ...]:
    """List availability and audit status without loading unapproved geometry."""
    payload = _load_payload_v394()
    result = []
    for name, row in sorted(payload["circuits"].items()):
        result.append({
            "circuit_name": name,
            "quality_status": row["quality_status"],
            "quality_note": row["quality_note"],
            "source_file": row["source_file"],
        })
    for name, note in sorted(payload.get("missing_circuits", {}).items()):
        if name == "Imola":
            result.append({
                "circuit_name": name,
                "quality_status": "gameplay_locked_9m_uniform_corridor",
                "quality_note": "Locked gameplay assumption: uniform 9 m total corridor (4.5 m per side), not surveyed or FIA-certified.",
                "source_file": "V361/expanded_missing_circuit_centerlines_v361.json",
            })
        else:
            result.append({
                "circuit_name": name,
                "quality_status": "missing",
                "quality_note": note,
                "source_file": "",
            })
    return tuple(result)


def load_track_geometry_v394(
    circuit_name: str,
    *,
    allow_unvalidated: bool = False,
) -> LoadedTrackGeometryV394:
    """Load a circuit geometry; default policy permits only V136 pilot-accepted tracks."""
    if circuit_name == "Imola":
        if not allow_unvalidated:
            raise ValueError(
                "V394 refuses provisional Imola geometry by default; "
                "set allow_unvalidated=True for the explicitly provisional gameplay corridor."
            )
        candidate = load_track_geometry_v396("Imola", allow_research_candidate=True)
        points = tuple(
            TrackCentrelinePointV393(point.distance_m, point.x_m, point.y_m, 4.5, 4.5)
            for point in candidate.geometry.points
        )
        geometry = TrackGeometryV393(candidate.geometry.circuit_length_m, points)
        return LoadedTrackGeometryV394(
            "Imola", geometry,
            tuple(4.5 for _ in points), tuple(4.5 for _ in points),
            "gameplay_locked_9m_uniform_corridor",
            "Gameplay/duel QA approximation only: uniform 9 m total corridor (4.5 m per side). "
            "Not a surveyed local width profile, not FIA track-limit certification; "
            "V361 centreline retained and V396 telemetry alignment remains rejected.",
            candidate.quality.source_file, candidate.source_commit,
        )

    payload = _load_payload_v394()
    row = payload["circuits"].get(circuit_name)
    if row is None:
        missing = payload.get("missing_circuits", {})
        if circuit_name in missing:
            raise ValueError(f"V394 geometry unavailable for {circuit_name}: {missing[circuit_name]}")
        raise ValueError(f"V394 unknown circuit: {circuit_name}")
    status = row.get("quality_status")
    if status == "rejected_geometry_mismatch":
        raise ValueError(f"V394 refuses rejected geometry for {circuit_name}: {row['quality_note']}")
    if status != "accepted_for_pilot" and not allow_unvalidated:
        raise ValueError(
            f"V394 refuses unaudited geometry for {circuit_name}; "
            "set allow_unvalidated=True only for research, never production."
        )
    raw_points = row.get("points")
    if not isinstance(raw_points, list) or len(raw_points) < 3:
        raise ValueError(f"V394 malformed centreline point list for {circuit_name}")
    points = []
    widths_right = []
    widths_left = []
    previous_s = -1.0
    for raw in raw_points:
        if not isinstance(raw, list) or len(raw) != 5:
            raise ValueError(f"V394 malformed centreline row for {circuit_name}")
        s, x, y, right, left = (float(value) for value in raw)
        if not all(map(isfinite, (s, x, y, right, left))):
            raise ValueError(f"V394 non-finite centreline data for {circuit_name}")
        if s <= previous_s or right <= 0 or left <= 0:
            raise ValueError(f"V394 invalid order or track width for {circuit_name}")
        points.append(TrackCentrelinePointV393(s, x, y, right, left))
        widths_right.append(right)
        widths_left.append(left)
        previous_s = s
    length = float(row["circuit_length_m"])
    if length <= previous_s:
        raise ValueError(f"V394 circuit length does not close the centreline for {circuit_name}")
    return LoadedTrackGeometryV394(
        circuit_name, TrackGeometryV393(length, tuple(points)),
        tuple(widths_right), tuple(widths_left), status,
        row["quality_note"], row["source_file"],
    )


__all__ = [
    "LoadedTrackGeometryV394", "list_track_geometry_quality_v394",
    "load_track_geometry_v394",
]
