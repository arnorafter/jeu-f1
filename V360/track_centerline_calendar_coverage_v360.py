"""V360 — map verified source centerlines onto the official 18-GP calendar.

This is a coverage inventory only. It never substitutes source polyline length
for the frozen V115 geometry calibration and never derives physical parameters.
"""
from __future__ import annotations

from typing import Any, Sequence

VERSION = "V360"

# Explicit name crosswalk between V141 source labels and the canonical V114
# calendar. It maps identity only; it does not assert geometry equivalence.
SOURCE_TO_OFFICIAL_GP_V360 = {
    "Abu Dhabi": "Abu Dhabi",
    "Australie": "Australia",
    "Autriche": "Autriche",
    "Espagne": "Espagne",
    "Brésil": "Brazil",
    "Canada": "Canada",
    "Chine": "China",
    "Japon": "Japon",
    "Mexique": "Mexico",
    "Zandvoort": "Zandvoort",
    "États-Unis (COTA)": "États-Unis",
    "Monza": "Monza",
}


def audit_centerline_calendar_coverage_v360(
    dataset: dict[str, Any],
    official_gps: Sequence[str],
) -> dict[str, Any]:
    """Report one-to-one V141 centerline coverage against a supplied calendar."""
    if not isinstance(dataset, dict):
        raise ValueError("V360 dataset must be an object")
    if isinstance(official_gps, (str, bytes)) or not isinstance(official_gps, Sequence):
        raise ValueError("V360 official calendar must be a sequence")
    calendar = tuple(official_gps)
    if not calendar or any(not isinstance(gp, str) or not gp.strip() for gp in calendar):
        raise ValueError("V360 official calendar names must be non-empty strings")
    if len(set(calendar)) != len(calendar):
        raise ValueError("V360 official calendar names must be unique")

    tracks = dataset.get("tracks")
    if not isinstance(tracks, list) or dataset.get("track_count") != len(tracks):
        raise ValueError("V360 source track count does not match its track list")

    source_names: set[str] = set()
    mapped: list[dict[str, str]] = []
    unmapped: list[str] = []
    for track in tracks:
        if not isinstance(track, dict):
            raise ValueError("V360 every source track must be an object")
        name = track.get("circuit")
        if not isinstance(name, str) or not name.strip() or name in source_names:
            raise ValueError("V360 source circuit names must be non-empty and unique")
        source_names.add(name)
        official = SOURCE_TO_OFFICIAL_GP_V360.get(name)
        if official is None:
            unmapped.append(name)
            continue
        if official not in calendar:
            raise ValueError(f"V360 crosswalk target is not in the official calendar: {official}")
        mapped.append({"source_circuit": name, "official_gp": official})

    targets = [row["official_gp"] for row in mapped]
    if len(set(targets)) != len(targets):
        raise ValueError("V360 multiple source tracks map to the same official Grand Prix")

    covered = set(targets)
    missing = [gp for gp in calendar if gp not in covered]
    return {
        "version": VERSION,
        "status": "partial" if missing or unmapped else "complete",
        "source": dataset.get("source"),
        "source_commit": dataset.get("source_commit"),
        "official_gp_count": len(calendar),
        "source_track_count": len(tracks),
        "mapped_centerline_count": len(mapped),
        "missing_official_gps": missing,
        "unmapped_source_tracks": sorted(unmapped),
        "mapping": mapped,
        "limitations": [
            "Coverage is a name crosswalk only, not a physical calibration.",
            "V141 source centerlines do not replace the frozen V115 geometry profiles.",
            "No missing centerline is generated, interpolated, or inferred.",
            "No vehicle dynamics, Safety Car speed, spatial queue, or sporting rule is derived.",
        ],
    }


__all__ = [
    "VERSION",
    "SOURCE_TO_OFFICIAL_GP_V360",
    "audit_centerline_calendar_coverage_v360",
]
