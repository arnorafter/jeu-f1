"""V223 — adapt the complete 18-circuit portion source to V161.

The adapter uses the 1,350 ordered portions already archived in V132 and the
four explicitly provisional category-speed references from V130. It does not
invent speed values, infer a radius-to-speed law, or label the result empirical.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V161.f1_time_step_motion_engine_v161 import (
    TrackProfileV161,
    TrackSpeedPointV161,
)

PROVENANCE = "MODELLED_FROM_EXISTING_ORDERED_GEOMETRY_AND_PROVISIONAL_CATEGORY_SPEEDS"
EXPECTED_CIRCUITS = 18


@dataclass(frozen=True)
class CircuitMotionProfileV223:
    gp: str
    track: TrackProfileV161
    portion_count: int
    category_speed_reference_kmh: dict[str, float]
    geometry_quality_note: str | None
    provenance: str = PROVENANCE


def build_circuit_motion_profile_v223(gp: str) -> CircuitMotionProfileV223:
    """Build one V161-compatible speed envelope from ordered V132 portions."""
    geometry = load_detailed_portion_geometry_v132()
    references = load_base_chrono_reference_v130()
    if gp not in geometry["portions_by_gp"]:
        raise ValueError(f"Unknown official circuit: {gp!r}")

    speeds = references["method"]["segment_speed_reference_kmh"]
    portions = geometry["portions_by_gp"][gp]
    points: list[TrackSpeedPointV161] = []
    distance_m = 0.0
    for portion in portions:
        segment = portion["segment"]
        if segment not in speeds:
            raise ValueError(f"{gp}: no existing category speed for {segment!r}")
        points.append(TrackSpeedPointV161(
            distance_m=round(distance_m, 6),
            speed_limit_kmh=float(speeds[segment]),
        ))
        distance_m += float(portion["length_m"])

    if len(points) != len(portions) or len(points) < 3:
        raise ValueError(f"{gp}: incomplete ordered speed profile")
    metadata: dict[str, Any] = geometry["circuit_metadata"][gp]
    source_length = float(metadata["centerline_length_m"])
    if abs(distance_m - source_length) > 1.0:
        raise ValueError(
            f"{gp}: portion length differs from source centerline by "
            f"{distance_m - source_length:.3f} m"
        )

    track = TrackProfileV161(distance_m, points)
    return CircuitMotionProfileV223(
        gp=gp,
        track=track,
        portion_count=len(portions),
        category_speed_reference_kmh={
            key: float(value) for key, value in speeds.items()
        },
        geometry_quality_note=metadata.get("quality_note"),
    )


def build_all_circuit_motion_profiles_v223() -> tuple[CircuitMotionProfileV223, ...]:
    """Return all 18 official circuits, including Hockenheim and Nürburgring."""
    geometry = load_detailed_portion_geometry_v132()
    profiles = tuple(
        build_circuit_motion_profile_v223(gp)
        for gp in geometry["portions_by_gp"]
    )
    if len(profiles) != EXPECTED_CIRCUITS:
        raise ValueError(
            f"Expected all {EXPECTED_CIRCUITS} official circuits, got {len(profiles)}"
        )
    if len({profile.gp for profile in profiles}) != EXPECTED_CIRCUITS:
        raise ValueError("Circuit profile names must be unique")
    return profiles


def build_circuit_motion_profile_manifest_v223() -> dict[str, Any]:
    profiles = build_all_circuit_motion_profiles_v223()
    return {
        "version": "V223",
        "profile_count": len(profiles),
        "provenance": PROVENANCE,
        "speed_reference_status": "provisional_distribution_only",
        "speed_reference_source": "V130/base_chrono_reference_v130.json",
        "ordered_geometry_source": "V132/portion_geometry_v132.part*.txt",
        "circuits": [
            {
                "gp": profile.gp,
                "length_m": round(profile.track.length, 6),
                "portion_count": profile.portion_count,
                "speed_point_count": len(profile.track.points),
                "geometry_quality_note": profile.geometry_quality_note,
                "provenance": profile.provenance,
            }
            for profile in profiles
        ],
        "limitations": [
            "The four category speeds are existing provisional V0 allocation references, not measured speed limits.",
            "The speed envelope follows the ordered geometric category sequence; it is not an empirical GPS speed trace.",
            "No lateral acceleration, tyre grip, banking, camber, weather, traffic, DRS, or vehicle-specific speed effect is inferred.",
            "Hockenheim and Nürburgring are included from their geometry even though V130 has no 2024 qualifying anchor for them.",
            "Vehicle acceleration, braking and maximum-speed parameters remain separate explicit inputs to V161.",
        ],
    }


__all__ = [
    "CircuitMotionProfileV223",
    "build_circuit_motion_profile_v223",
    "build_all_circuit_motion_profiles_v223",
    "build_circuit_motion_profile_manifest_v223",
]
