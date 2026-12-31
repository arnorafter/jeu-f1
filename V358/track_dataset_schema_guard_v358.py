"""V358 — fail-closed schema guards around the V141 geometry source audit.

V358 validates record/container types before delegating geometry checks to V357.
It does not alter source coordinates or derive race/vehicle physics.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from track_geometry_integrity_audit_v357 import audit_centerline_dataset_v357


def audit_track_dataset_schema_v358(dataset: Any) -> dict[str, Any]:
    if not isinstance(dataset, Mapping):
        raise ValueError("Dataset root must be a JSON object")

    tracks = dataset.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("Dataset tracks must be a non-empty list")

    for index, track in enumerate(tracks):
        if not isinstance(track, Mapping):
            raise ValueError(f"Track at index {index} must be a JSON object")
        if not isinstance(track.get("circuit"), str):
            raise ValueError(f"Track at index {index} must have a string circuit identity")
        if not isinstance(track.get("points"), list):
            raise ValueError(f"Track at index {index} must have a points list")

    # V357 remains the single implementation of geometry-level validation.
    report = audit_centerline_dataset_v357(dict(dataset))
    return {
        "schema_version": 1,
        "audit": "V358_TRACK_DATASET_SCHEMA_GUARD",
        "validated_track_count": report["validated_track_count"],
        "geometry_audit": report,
        "limitations": [
            "This guard validates JSON container and record types only.",
            "V357 remains responsible for coordinate and segment integrity.",
            "No track calibration, vehicle physics, or race behavior is inferred.",
        ],
    }


__all__ = ["audit_track_dataset_schema_v358"]
