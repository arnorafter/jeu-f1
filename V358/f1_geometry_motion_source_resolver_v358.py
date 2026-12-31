"""V358 — explicit, provenance-preserving circuit geometry -> motion profiles.

V358 exposes two deliberately distinct sources accepted by V161:
- V223: all 18 official circuits, ordered V132 portions plus provisional V130
  category-speed references.
- V141: 12 externally sourced centerlines, converted by V162 only when the
  caller supplies explicit modelling assumptions.

V115 simplified profiles are retained as a separate reference and are rejected
as direct motion inputs: length and category percentages are not local speed
limits. No source is silently substituted and no production calibration is
claimed.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V161.f1_time_step_motion_engine_v161 import TrackProfileV161, TrackSpeedPointV161
from V162.f1_geometry_speed_profile_v162 import derive_speed_profile_v162
from V223.f1_circuit_motion_profile_adapter_v223 import (
    PROVENANCE as V223_PROVENANCE,
    build_circuit_motion_profile_v223,
)

SourceKindV358 = Literal["ordered_portions_v223", "centerline_v141_modelled"]

V141_TO_OFFICIAL_V358 = {
    "Abu Dhabi": "Abu Dhabi",
    "Australie": "Australia",
    "Autriche": "Autriche",
    "Espagne": "Espagne",
    "Brésil": "Brazil",
    "Canada": "Canada",
    "Chine": "Chine",
    "Japon": "Japon",
    "Mexique": "Mexico",
    "Zandvoort": "Zandvoort",
    "États-Unis (COTA)": "États-Unis",
    "Monza": "Monza",
}

PLANNED_CIRCUIT_CONFIGURATIONS_V358 = (
    {
        "name": "Monaco classique",
        "status": "PLANNED_NOT_IN_OFFICIAL_CALENDAR",
        "counts_toward_current_official_calendar": False,
    },
    {
        "name": "Monaco redessiné",
        "status": "PLANNED_NOT_IN_OFFICIAL_CALENDAR",
        "counts_toward_current_official_calendar": False,
    },
)


@dataclass(frozen=True)
class MotionTrackProfileV358:
    circuit: str
    track: TrackProfileV161
    source_kind: str
    geometry_source: str
    speed_source: str
    provenance: str
    calibration_status: str
    modelling_assumptions: dict[str, float] | None = None


def _repository_root_v358() -> Path:
    return Path(__file__).resolve().parents[1]


def _load_v141_dataset_v358() -> dict[str, Any]:
    path = _repository_root_v358() / "V141" / "tumftm_track_centerlines_v141.json"
    return json.loads(path.read_text(encoding="utf-8"))


def build_motion_track_profile_v358(
    circuit: str,
    *,
    source_kind: SourceKindV358,
    max_lateral_accel_mps2: float | None = None,
    max_speed_kmh: float | None = None,
    smoothing_radius_points: int = 2,
) -> MotionTrackProfileV358:
    """Resolve one explicit source into a V161 track profile.

    No automatic fallback is allowed. V141 needs both explicit V162 modelling
    assumptions. V223 needs no new assumptions but remains provisional. V115
    is deliberately not a source_kind because it lacks local speed points.
    """
    if circuit not in OFFICIAL_GPS:
        raise ValueError(f"Unknown official circuit: {circuit!r}")

    if source_kind == "ordered_portions_v223":
        if max_lateral_accel_mps2 is not None or max_speed_kmh is not None:
            raise ValueError("V223 uses its existing provisional references; V162 assumptions do not apply")
        profile = build_circuit_motion_profile_v223(circuit)
        return MotionTrackProfileV358(
            circuit=circuit,
            track=profile.track,
            source_kind=source_kind,
            geometry_source="V132_ORDERED_PORTIONS_18_CIRCUITS",
            speed_source="V130_PROVISIONAL_CATEGORY_SPEED_REFERENCES",
            provenance=profile.provenance,
            calibration_status="PROVISIONAL_EXPLORATORY_ONLY",
        )

    if source_kind == "centerline_v141_modelled":
        if max_lateral_accel_mps2 is None or max_speed_kmh is None:
            raise ValueError("V141 requires explicit max_lateral_accel_mps2 and max_speed_kmh assumptions")
        source_name = next(
            (name for name, official in V141_TO_OFFICIAL_V358.items() if official == circuit),
            None,
        )
        if source_name is None:
            raise ValueError(f"{circuit}: no V141 centerline is available; no fallback is performed")
        dataset = _load_v141_dataset_v358()
        source_track = next(
            (row for row in dataset["tracks"] if row.get("circuit") == source_name),
            None,
        )
        if source_track is None:
            raise ValueError(f"{circuit}: V141 mapping has no matching source centerline")
        length_m, speed_points = derive_speed_profile_v162(
            source_track["points"],
            max_lateral_accel_mps2=max_lateral_accel_mps2,
            max_speed_kmh=max_speed_kmh,
            smoothing_radius_points=smoothing_radius_points,
        )
        track = TrackProfileV161(
            length_m,
            tuple(
                TrackSpeedPointV161(point.distance_m, point.speed_limit_kmh)
                for point in speed_points
            ),
        )
        return MotionTrackProfileV358(
            circuit=circuit,
            track=track,
            source_kind=source_kind,
            geometry_source="V141_TUMFTM_EXTERNAL_CENTERLINE_SOURCE",
            speed_source="V162_MODELLED_FROM_EXPLICIT_LATERAL_ACCELERATION_AND_SPEED_CAP",
            provenance="MODELLED_GEOMETRY_NOT_EMPIRICAL",
            calibration_status="MODEL_ASSUMPTIONS_ONLY_NOT_PRODUCTION_CALIBRATION",
            modelling_assumptions={
                "max_lateral_accel_mps2": float(max_lateral_accel_mps2),
                "max_speed_kmh": float(max_speed_kmh),
                "smoothing_radius_points": float(smoothing_radius_points),
            },
        )

    raise ValueError(
        "Unsupported motion source. V115 simplified geometry cannot be used "
        "as a local speed profile; choose an explicit V223 or V141 source."
    )


def build_geometry_motion_source_inventory_v358() -> dict[str, Any]:
    """Describe available source scopes without conflating their meanings."""
    root = _repository_root_v358()
    v115 = json.loads((root / "V115" / "circuit_geometry_v115.json").read_text(encoding="utf-8"))
    v141 = _load_v141_dataset_v358()
    from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132

    v132 = load_detailed_portion_geometry_v132()
    v223_profiles = tuple(build_circuit_motion_profile_v223(gp) for gp in OFFICIAL_GPS)
    return {
        "version": "V358",
        "official_calendar_count": len(OFFICIAL_GPS),
        "official_calendar": list(OFFICIAL_GPS),
        "planned_future_configurations": {
            "count": len(PLANNED_CIRCUIT_CONFIGURATIONS_V358),
            "configurations": [dict(row) for row in PLANNED_CIRCUIT_CONFIGURATIONS_V358],
            "eventual_configuration_count_if_both_are_integrated": len(OFFICIAL_GPS) + len(PLANNED_CIRCUIT_CONFIGURATIONS_V358),
            "does_not_modify_current_official_calendar": True,
        },
        "sources": {
            "V115": {
                "count": v115["count"],
                "kind": "SIMPLIFIED_GEOMETRY_ONLY",
                "usable_as_local_motion_speed_profile": False,
            },
            "V141": {
                "count": v141["track_count"],
                "kind": "EXTERNAL_CENTERLINE_GEOMETRY_SOURCE",
                "usable_as_local_motion_speed_profile": "only_after_explicit_V162_modelling",
            },
            "V132": {
                "count": len(v132["portions_by_gp"]),
                "portion_count": sum(len(rows) for rows in v132["portions_by_gp"].values()),
                "kind": "ORDERED_PORTION_GEOMETRY",
                "usable_as_local_motion_speed_profile": "through_V223_with_provisional_V130_category_speeds",
            },
            "V223": {
                "count": len(v223_profiles),
                "kind": "V161_COMPATIBLE_PROVISIONAL_TRACK_PROFILES",
                "provenance": V223_PROVENANCE,
            },
        },
        "no_silent_fallback": True,
        "no_production_calibration_claim": True,
    }


__all__ = [
    "MotionTrackProfileV358",
    "PLANNED_CIRCUIT_CONFIGURATIONS_V358",
    "V141_TO_OFFICIAL_V358",
    "build_motion_track_profile_v358",
    "build_geometry_motion_source_inventory_v358",
]
