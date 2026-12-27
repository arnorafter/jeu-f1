"""V132 — detailed per-portion circuit base chronos.

Uses the audited 1,350 successive geometric portions. Category speeds remain
the explicitly provisional V0 GPS means; each circuit is normalized to its
approved qualifying anchor minus exactly 1.000 s. No radius-speed law or
new vehicle coefficient is invented.
"""
from __future__ import annotations

import base64
import lzma
import json
import math
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V120.f1_car_potential_generator_v120 import calculate_team_gp_car_potential_v120
from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130

DATA_FILES = tuple(Path(__file__).with_name(f"portion_geometry_v132.part{index}.txt") for index in (1, 2, 3))
CATEGORY_TO_SEGMENT = {
    "Ligne droite": "straight",
    "Virage rapide": "fast",
    "Virage moyen": "medium",
    "Virage lent": "slow",
}
EXPECTED_PORTIONS = 1350
TOLERANCE = 1e-7


def load_detailed_portion_geometry_v132() -> dict[str, Any]:
    encoded = "".join(path.read_text(encoding="ascii").strip() for path in DATA_FILES)
    payload = json.loads(lzma.decompress(base64.b64decode(encoded)).decode("utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("V132 unsupported detailed geometry schema")
    metadata = payload.get("circuit_metadata")
    portions = payload.get("portions")
    if not isinstance(metadata, dict) or set(metadata) != set(OFFICIAL_GPS):
        raise ValueError("V132 detailed geometry must cover the exact 18-GP calendar")
    if not isinstance(portions, list) or len(portions) != EXPECTED_PORTIONS:
        raise ValueError("V132 requires exactly 1,350 detailed circuit portions")
    by_gp: dict[str, list[dict[str, Any]]] = {gp: [] for gp in OFFICIAL_GPS}
    next_number = {gp: 1 for gp in OFFICIAL_GPS}
    for row in portions:
        if not isinstance(row, list) or len(row) != 7:
            raise ValueError("V132 malformed detailed portion row")
        gp, number, category, length_m, radius_m, point_start, point_end = row
        if gp not in by_gp or number != next_number[gp]:
            raise ValueError(f"V132 invalid or unordered portion sequence for {gp!r}")
        if category not in CATEGORY_TO_SEGMENT:
            raise ValueError(f"V132 unsupported geometric category: {category!r}")
        if not isinstance(length_m, (int, float)) or not math.isfinite(length_m) or length_m <= 0:
            raise ValueError(f"V132 invalid portion length for {gp} #{number}")
        if not isinstance(radius_m, (int, float)) or not math.isfinite(radius_m) or radius_m <= 0:
            raise ValueError(f"V132 invalid estimated radius for {gp} #{number}")
        if type(point_start) is not int or type(point_end) is not int:
            raise ValueError(f"V132 invalid source point indices for {gp} #{number}")
        by_gp[gp].append({
            "number": number, "category": category,
            "segment": CATEGORY_TO_SEGMENT[category],
            "length_m": float(length_m), "radius_m": float(radius_m),
            "point_start": point_start, "point_end": point_end,
        })
        next_number[gp] += 1
    counts = {gp: len(rows) for gp, rows in by_gp.items()}
    if sum(counts.values()) != EXPECTED_PORTIONS or any(not rows for rows in by_gp.values()):
        raise ValueError("V132 detailed portion inventory is incomplete")
    return {
        "schema_version": 1,
        "source_workbook": payload["source_workbook"],
        "source_sheets": payload["source_sheets"],
        "circuit_metadata": metadata,
        "portions_by_gp": by_gp,
        "portion_counts": counts,
        "quality_rules": payload["quality_rules"],
        "portion_count": EXPECTED_PORTIONS,
    }


def calculate_detailed_circuit_base_chrono_v132(gp: str) -> dict[str, Any]:
    """Return a detailed base row for every GP; never invent an unanchored time."""
    geometry = load_detailed_portion_geometry_v132()
    data = load_base_chrono_reference_v130()
    if gp not in geometry["portions_by_gp"]:
        raise ValueError(f"V132 unknown Grand Prix: {gp!r}")
    method = data["method"]
    speeds = method["segment_speed_reference_kmh"]
    raw_segment_times = {segment: 0.0 for segment in ("slow", "medium", "fast", "straight")}
    distances = {segment: 0.0 for segment in raw_segment_times}
    portions = geometry["portions_by_gp"][gp]
    for portion in portions:
        segment = portion["segment"]
        distances[segment] += portion["length_m"]
        raw_segment_times[segment] += portion["length_m"] / (speeds[segment] / 3.6)
    metadata = geometry["circuit_metadata"][gp]
    geometry_total = sum(distances.values())
    centerline = float(metadata["centerline_length_m"])
    length_difference_pct = metadata.get("length_difference_pct")
    quality_note = metadata.get("quality_note")
    geometry_warnings = []
    if isinstance(length_difference_pct, (int, float)) and abs(length_difference_pct) > 1.0:
        geometry_warnings.append(
            f"Écart de longueur de {length_difference_pct:+.3f} % par rapport à la référence GeoJSON : layout à contrôler."
        )
    if isinstance(quality_note, str) and quality_note.startswith("COARSE"):
        geometry_warnings.append(quality_note)
    portion_counts = {
        segment: sum(1 for row in portions if row["segment"] == segment)
        for segment in raw_segment_times
    }
    reference = data["circuits"].get(gp)
    if reference is None:
        if gp not in data.get("missing_circuits", []):
            raise ValueError(f"V132 no approved qualifying reference is configured for {gp}")
        return {
            "gp": gp,
            "best_qualifying_lap_2024_s": None,
            "anchor_qualifying_lap_s": None,
            "anchor_source_year": None,
            "anchor_session": None,
            "anchor_source_url": None,
            "perfect_car_offset_s": method["perfect_car_offset_s"],
            "base_chrono_s": None,
            "segment_times_s": None,
            "segment_distance_m": distances,
            "geometry_total_length_m": geometry_total,
            "centerline_length_m": centerline,
            "portion_count": len(portions),
            "portion_count_by_segment": portion_counts,
            "length_difference_vs_centerline_m": geometry_total - centerline,
            "source_length_difference_vs_geojson_pct": length_difference_pct,
            "geometry_quality_note": quality_note,
            "geometry_warnings": geometry_warnings,
            "overlay_exposures": ["braking", "traction"],
            "segment_speed_reference_kmh": speeds,
            "segment_speed_reference_status": method.get("segment_speed_reference_status"),
            "status": "geometry_integrated_chrono_anchor_pending",
            "chrono_unavailable_reason": "No approved qualifying chrono anchor exists for this circuit; geometry is integrated but no lap time is fabricated.",
            "scope": "geometry_only_no_base_chrono_or_race_pace_claim",
            "radius_usage": "preserved_for_future_calibration_not_converted_to_speed_without_validated_model",
        }
    raw_total = sum(raw_segment_times.values())
    base = reference["best_qualifying_lap_s"] + method["perfect_car_offset_s"]
    if raw_total <= 0 or base <= 0:
        raise ValueError(f"V132 invalid raw or anchored base chrono for {gp}")
    scale = base / raw_total
    segment_times = {segment: value * scale for segment, value in raw_segment_times.items()}
    if abs(sum(segment_times.values()) - base) > TOLERANCE:
        raise ValueError(f"V132 segment times do not reconcile to the base chrono for {gp}")
    return {
        "gp": gp,
        "best_qualifying_lap_2024_s": reference["best_qualifying_lap_s"] if reference.get("anchor_source_year") == 2024 else None,
        "anchor_qualifying_lap_s": reference["best_qualifying_lap_s"],
        "anchor_source_year": reference.get("anchor_source_year", 2024),
        "anchor_session": reference.get("anchor_session"),
        "anchor_source_url": reference.get("anchor_source_url"),
        "anchor_source_description": reference.get("anchor_source_description"),
        "perfect_car_offset_s": method["perfect_car_offset_s"],
        "base_chrono_s": base,
        "segment_times_s": segment_times,
        "segment_distance_m": distances,
        "geometry_total_length_m": geometry_total,
        "centerline_length_m": centerline,
        "portion_count": len(portions),
        "portion_count_by_segment": portion_counts,
        "length_difference_vs_centerline_m": geometry_total - centerline,
        "source_length_difference_vs_geojson_pct": length_difference_pct,
        "geometry_quality_note": quality_note,
        "geometry_warnings": geometry_warnings,
        "overlay_exposures": ["braking", "traction"],
        "segment_speed_reference_kmh": speeds,
        "segment_speed_reference_status": method.get("segment_speed_reference_status"),
        "status": "detailed_portion_distance_with_provisional_category_speed_distribution",
        "scope": "neutral_circuit_base_only_no_team_setup_or_driver_effects",
        "radius_usage": "preserved_for_future_calibration_not_converted_to_speed_without_validated_model",
    }


def calculate_team_car_chrono_v132(team: str, gp: str) -> dict[str, Any]:
    if team not in OFFICIAL_TEAMS:
        raise ValueError(f"V132 unknown team: {team!r}")
    base = calculate_detailed_circuit_base_chrono_v132(gp)
    potential = calculate_team_gp_car_potential_v120(team, gp)
    gain = potential["car_gain_s_per_lap"]
    return {
        **base,
        "team": team,
        "engine_gain_s_per_lap": potential["engine_gain_s_per_lap"],
        "chassis_gain_s_per_lap": potential["chassis_gain_s_per_lap"],
        "car_gain_s_per_lap": gain,
        "chrono_after_car_s": (base["base_chrono_s"] - gain) if base["base_chrono_s"] is not None else None,
        "sign_convention": "positive_gain_reduces_lap_time; negative_gain_increases_lap_time",
        "base_chrono_available": base["base_chrono_s"] is not None,
        "scope": "detailed_base_plus_frozen_v120_engine_chassis_only_setup_and_driver_not_applied",
    }


def build_detailed_base_chrono_matrix_v132() -> tuple[dict[str, Any], ...]:
    """Return all 18 official circuits, with missing anchors explicitly unresolved."""
    rows = tuple(calculate_detailed_circuit_base_chrono_v132(gp) for gp in OFFICIAL_GPS)
    if len(rows) != 18 or tuple(row["gp"] for row in rows) != OFFICIAL_GPS:
        raise ValueError("V132 detailed base matrix must preserve the exact 18-GP calendar")
    return rows


def build_detailed_team_car_chrono_matrix_v132() -> tuple[dict[str, Any], ...]:
    rows = tuple(
        calculate_team_car_chrono_v132(team, gp)
        for gp in OFFICIAL_GPS
        for team in OFFICIAL_TEAMS
    )
    if len(rows) != 108:
        raise ValueError(f"V132 expected 108 team/circuit cells, found {len(rows)}")
    return rows


__all__ = [
    "load_detailed_portion_geometry_v132",
    "calculate_detailed_circuit_base_chrono_v132",
    "calculate_team_car_chrono_v132",
    "build_detailed_base_chrono_matrix_v132",
    "build_detailed_team_car_chrono_matrix_v132",
]
