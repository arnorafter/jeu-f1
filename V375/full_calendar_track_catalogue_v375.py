"""V375 — full 18-GP track catalogue assembled from audited V141 + V361 sources.

This adapter reuses V362's 18/18 calendar closure and V360's explicit identity
crosswalk. It never synthesizes missing geometry or missing track widths.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from full_calendar_geometry_closure_v362 import (
    OFFICIAL_GPS_V362, audit_full_calendar_geometry_v362,
)
from track_centerline_calendar_coverage_v360 import SOURCE_TO_OFFICIAL_GP_V360
from track_geometry_v375 import TrackGeometryV375


@dataclass(frozen=True)
class FullCalendarTrackV375:
    official_gp: str
    source_version: str
    source_circuit: str
    geometry: TrackGeometryV375
    # Widths are indexed one-to-one with centreline points; pair order is
    # (left, right) relative to the source point order / travel direction.
    track_widths_lr_m: tuple[tuple[float, float], ...] | None

    @property
    def widths_available(self) -> bool:
        return self.track_widths_lr_m is not None


def load_full_calendar_tracks_v375(v141_path: str | Path,
                                   v361_path: str | Path) -> dict[str, FullCalendarTrackV375]:
    """Load all 18 source-backed centre lines after V362 closure validation."""
    v141 = json.loads(Path(v141_path).read_text(encoding="utf-8"))
    v361 = json.loads(Path(v361_path).read_text(encoding="utf-8"))
    audit = audit_full_calendar_geometry_v362(v141, v361)
    if audit["mapped_centerline_count"] != 18:
        raise ValueError("V375 requires all 18 source-backed official centre lines")

    records: dict[str, tuple[str, dict[str, Any]]] = {}
    for item in v141["tracks"]:
        gp = SOURCE_TO_OFFICIAL_GP_V360[item["circuit"]]
        records[gp] = ("V141", item)
    for item in v361["tracks"]:
        records[item["official_gp"]] = ("V361", item)

    result = {}
    for gp in OFFICIAL_GPS_V362:
        version, item = records[gp]
        points = item["points"]
        widths = None
        if version == "V361" and item.get("widths_available"):
            raw_widths = item.get("track_widths_m")
            if not isinstance(raw_widths, list) or len(raw_widths) != len(points):
                raise ValueError(f"V375 {gp}: width profile must align with centreline points")
            parsed = []
            for row in raw_widths:
                if not isinstance(row, dict):
                    raise ValueError(f"V375 {gp}: malformed width record")
                left, right = row.get("left"), row.get("right")
                if (isinstance(left, bool) or isinstance(right, bool)
                        or not isinstance(left, (int, float))
                        or not isinstance(right, (int, float))
                        or left <= 0 or right <= 0):
                    raise ValueError(f"V375 {gp}: widths must be positive numeric metres")
                parsed.append((float(left), float(right)))
            widths = tuple(parsed)
        geometry = TrackGeometryV375.from_points(
            gp, points,
            provenance="TUMFTM_TRACK_DATABASE" if version == "V141"
            else "TUMFTM_TRACK_DATABASE",
        )
        result[gp] = FullCalendarTrackV375(
            official_gp=gp,
            source_version=version,
            source_circuit=item.get("circuit", gp),
            geometry=geometry,
            track_widths_lr_m=widths,
        )
    if tuple(result) != tuple(OFFICIAL_GPS_V362):
        raise ValueError("V375 full calendar order does not match the official 18-GP order")
    return result


__all__ = ["FullCalendarTrackV375", "load_full_calendar_tracks_v375"]
