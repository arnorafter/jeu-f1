"""V396 — audited 18-GP geometry catalogue with explicit production gates.

V394 contains 17 TUMFTM centre lines with widths. V361 adds the Imola
centreline from an independent GeoJSON source, but no widths. V396 reconciles
all 18 against the frozen V115 lap-length reference and V375 race-direction
registry. It does not promote length-consistent geometry to telemetry-validated
status: only Austin and Monza retain V136 pilot acceptance.

Abu Dhabi and Zandvoort remain blocked on layout/length mismatch. Imola remains
research-only until a trustworthy width profile and telemetry alignment exist.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393,
)

ROOT = Path(__file__).resolve().parents[1]
V141_PATH = ROOT / "V141" / "tumftm_track_centerlines_v141.json"
V361_PATH = ROOT / "V361" / "expanded_missing_circuit_centerlines_v361.json"
V394_PATH = ROOT / "V393" / "track_data" / "tumftm_centerlines_v393.json"
V115_PATH = ROOT / "V115" / "circuit_geometry_v115.json"
V375_ORIENTATION_PATH = ROOT / "V375" / "track_orientation_status_v375.json"
V178_TELEMETRY_PATH = ROOT / "V178" / "seven_circuit_event_validation_v178.json"

OFFICIAL_GPS_V396 = (
    "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
    "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
    "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
)
V141_TO_OFFICIAL_V396 = {
    "Abu Dhabi": "Abu Dhabi", "Mexique": "Mexico", "Canada": "Canada",
    "Brésil": "Brazil", "Australie": "Australia", "Monza": "Monza",
    "Espagne": "Espagne", "Autriche": "Autriche", "Zandvoort": "Zandvoort",
    "Japon": "Japon", "États-Unis (COTA)": "États-Unis", "Chine": "Chine",
}
PILOT_ACCEPTED_V396 = {"États-Unis", "Monza"}
MAX_LENGTH_DELTA_PCT_V396 = 1.0


@dataclass(frozen=True)
class TrackGeometryQualityV396:
    official_gp: str
    source_version: str
    source_file: str
    point_count: int
    source_length_m: float
    v115_reference_length_m: float
    length_delta_pct: float
    widths_available: bool
    width_coordinate_max_error_m: float | None
    race_direction: str
    source_order_status: str
    telemetry_alignment_status: str
    telemetry_alignment_rmse_m: float | None
    mean_lap_coverage_pct: float | None
    geometry_status: str
    quality_note: str


@dataclass(frozen=True)
class LoadedTrackGeometryV396:
    official_gp: str
    geometry: TrackGeometryV393
    quality: TrackGeometryQualityV396
    source_commit: str


def _read_json_v396(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"V396 expected a JSON object in {path.name}")
    return payload


def _closed_length_v396(points: list[tuple[float, float]]) -> float:
    if len(points) < 3:
        raise ValueError("V396 needs at least three unique centreline points")
    total = 0.0
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        segment = math.hypot(b[0] - a[0], b[1] - a[1])
        if not math.isfinite(segment) or segment <= 1e-8:
            raise ValueError("V396 centreline contains a zero-length/invalid segment")
        total += segment
    return total


def _load_all_v396() -> tuple[dict[str, TrackGeometryQualityV396],
                               dict[str, TrackGeometryV393], dict[str, str]]:
    v141 = _read_json_v396(V141_PATH)
    v361 = _read_json_v396(V361_PATH)
    v394 = _read_json_v396(V394_PATH)
    v115 = _read_json_v396(V115_PATH)
    orientation = _read_json_v396(V375_ORIENTATION_PATH)
    v178 = _read_json_v396(V178_TELEMETRY_PATH)

    if v141.get("track_count") != 12 or len(v141.get("tracks", [])) != 12:
        raise ValueError("V396 expected the pinned 12-record V141 source")
    if v361.get("version") != "V361" or len(v361.get("tracks", [])) != 6:
        raise ValueError("V396 expected the six additive V361 source records")
    if v394.get("schema_version") != 1 or v394.get("source", {}).get("commit") != "e59595d1f3573b30d1ded6a08984935b957688e0":
        raise ValueError("V396 V394 width pack does not match its pinned source commit")
    if tuple(row.get("gp") for row in v115.get("circuits", [])) != OFFICIAL_GPS_V396:
        raise ValueError("V396 V115 lap-length reference does not match the official 18-GP calendar")
    if orientation.get("version") != "V375" or orientation.get("official_gp_count") != 18:
        raise ValueError("V396 orientation registry is not the expected V375 18-GP registry")
    if v178.get("version") != "V178" or len(v178.get("circuits", [])) != 7:
        raise ValueError("V396 requires the pinned V178 seven-circuit raw GPS/car_data audit")

    source_points: dict[str, tuple[tuple[float, float], ...]] = {}
    source_version: dict[str, str] = {}
    source_file: dict[str, str] = {}
    for item in v141["tracks"]:
        source_name = item.get("circuit")
        gp = V141_TO_OFFICIAL_V396.get(source_name)
        if gp is None or gp in source_points:
            raise ValueError(f"V396 unmapped or duplicate V141 circuit: {source_name}")
        pts = tuple((float(p[0]), float(p[1])) for p in item["points"])
        source_points[gp] = pts
        source_version[gp] = "V141"
        source_file[gp] = str(item.get("file", source_name))
    for item in v361["tracks"]:
        gp = item.get("official_gp")
        if gp not in OFFICIAL_GPS_V396 or gp in source_points:
            raise ValueError(f"V396 unexpected or duplicate V361 circuit: {gp}")
        pts = tuple((float(p[0]), float(p[1])) for p in item["points"])
        if len(pts) >= 2 and pts[0] == pts[-1]:
            pts = pts[:-1]
        source_points[gp] = pts
        source_version[gp] = "V361"
        source_file[gp] = str(item.get("source_file", item.get("circuit", gp)))
    if set(source_points) != set(OFFICIAL_GPS_V396):
        missing = sorted(set(OFFICIAL_GPS_V396) - set(source_points))
        raise ValueError(f"V396 full-calendar source closure failed: {missing}")

    widths_by_gp = v394.get("circuits", {})
    if not isinstance(widths_by_gp, dict) or len(widths_by_gp) != 17:
        raise ValueError("V396 expected 17 width-bearing TUMFTM records")
    orientation_by_gp = {row.get("official_gp"): row for row in orientation.get("tracks", [])}
    if set(orientation_by_gp) != set(OFFICIAL_GPS_V396):
        raise ValueError("V396 orientation registry does not cover all 18 circuits")

    v178_name_to_gp = {
        "Bahrain": "Bahreïn", "Silverstone": "Silverstone", "Spa": "Belgique",
        "Canada": "Canada", "Japan": "Japon", "Monza": "Monza", "Austria": "Autriche",
    }
    telemetry_by_gp = {
        v178_name_to_gp[row["circuit"]]: row for row in v178["circuits"]
        if row.get("circuit") in v178_name_to_gp
    }
    if len(telemetry_by_gp) != 7:
        raise ValueError("V396 V178 telemetry mapping must cover seven unique official GPs")
    telemetry_exclusions: dict[str, dict[str, Any]] = {}
    for exclusion in v178.get("exclusions", []):
        name = exclusion.get("circuit")
        if name in {"Abu Dhabi", "Imola", "Spain/Barcelona", "Brazil"}:
            gp = {"Spain/Barcelona": "Espagne"}.get(name, name)
            telemetry_exclusions[gp] = exclusion
        elif name == "Mexico, China, Zandvoort, Australia":
            for gp in ("Mexico", "Chine", "Zandvoort", "Australia"):
                telemetry_exclusions[gp] = exclusion
        elif name == "Hockenheim, Nürburgring":
            for gp in ("Hockenheim", "Nürburgring"):
                telemetry_exclusions[gp] = exclusion

    references = {row["gp"]: float(row["lap_length_m"]) for row in v115["circuits"]}
    quality: dict[str, TrackGeometryQualityV396] = {}
    geometries: dict[str, TrackGeometryV393] = {}
    source_commits: dict[str, str] = {}

    for gp in OFFICIAL_GPS_V396:
        raw_points = source_points[gp]
        source_length = _closed_length_v396(list(raw_points))
        width_record = widths_by_gp.get(gp)
        max_coordinate_error: float | None = None
        track_points: list[TrackCentrelinePointV393] = []

        if width_record is not None:
            rows = width_record.get("points")
            if not isinstance(rows, list) or len(rows) != len(raw_points):
                raise ValueError(f"V396 {gp}: width/centreline point count mismatch")
            errors = []
            for xy, row in zip(raw_points, rows):
                if not isinstance(row, list) or len(row) != 5:
                    raise ValueError(f"V396 {gp}: malformed width-bearing point")
                station, x, y, width_right, width_left = map(float, row)
                errors.append(math.hypot(x - xy[0], y - xy[1]))
                if not all(map(math.isfinite, (station, x, y, width_right, width_left))):
                    raise ValueError(f"V396 {gp}: non-finite track geometry/width")
                if width_right <= 0 or width_left <= 0:
                    raise ValueError(f"V396 {gp}: track widths must be positive")
                track_points.append(TrackCentrelinePointV393(
                    station, x, y, width_right, width_left
                ))
            max_coordinate_error = max(errors, default=0.0)
            if max_coordinate_error > 0.05:
                raise ValueError(f"V396 {gp}: width data does not match source centreline")
            circuit_length = float(width_record["circuit_length_m"])
            if abs(circuit_length - source_length) > 0.05:
                raise ValueError(f"V396 {gp}: source length and width-pack length disagree")
            source_commits[gp] = str(width_record.get("source_commit", v394["source"]["commit"]))
            source_file[gp] = str(width_record.get("source_file", source_file[gp]))
        else:
            # Imola is the sole non-TUMFTM geometry source. Preserve its measured
            # polyline length and explicitly leave both track widths unavailable.
            station = 0.0
            for index, (x, y) in enumerate(raw_points):
                if index:
                    px, py = raw_points[index - 1]
                    station += math.hypot(x - px, y - py)
                track_points.append(TrackCentrelinePointV393(station, x, y))
            circuit_length = source_length
            source_commits[gp] = str(next(
                row["source_commit"] for row in v361["tracks"]
                if row["official_gp"] == gp
            ))

        reference_length = references[gp]
        delta_pct = 100.0 * (source_length - reference_length) / reference_length
        orientation_row = orientation_by_gp[gp]
        if orientation_row.get("race_direction_status") != "VERIFIED_F1DB":
            raise ValueError(f"V396 {gp}: race direction is not evidence-verified")
        if orientation_row.get("source_order_status") != "SOURCE_ORDER_IS_RACE_DIRECTION":
            raise ValueError(f"V396 {gp}: source point order is not verified as race direction")
        if orientation_row.get("source_winding_matches_direction") is not True:
            raise ValueError(f"V396 {gp}: source winding and race direction disagree")
        direction = str(orientation_row["race_direction"])
        telemetry_row = telemetry_by_gp.get(gp)
        telemetry_exclusion = telemetry_exclusions.get(gp)
        telemetry_rmse = (
            float(telemetry_row["alignment_rmse_m"]) if telemetry_row is not None
            else float(telemetry_exclusion["alignment_rmse_m"])
            if telemetry_exclusion is not None and "alignment_rmse_m" in telemetry_exclusion
            else None
        )
        mean_coverage = (
            float(telemetry_row["mean_lap_coverage_pct"]) if telemetry_row is not None
            else None
        )
        if gp in PILOT_ACCEPTED_V396:
            telemetry_status = "v136_pilot_accepted"
        elif telemetry_row is not None:
            telemetry_status = "v178_synchronized_gps_car_data_passed"
        elif telemetry_exclusion is not None:
            raw_status = telemetry_exclusion.get("status")
            telemetry_status = {
                "excluded_alignment": "rejected_alignment",
                "excluded_session_mismatch": "session_mismatch",
                "raw_car_data_missing": "qualifying_car_data_missing_in_v178_source",
                "no_continuous_telemetry": "no_continuous_telemetry",
            }.get(raw_status, "not_audited")
        else:
            telemetry_status = "not_audited"

        if gp in PILOT_ACCEPTED_V396:
            status = "pilot_accepted"
            note = "V136 GPS/portion alignment accepted; source widths and direction reconciled."
        elif abs(delta_pct) > MAX_LENGTH_DELTA_PCT_V396:
            status = "rejected_length_mismatch"
            note = "Source layout differs from the frozen V115 lap-length reference by more than 1%; production use blocked."
        elif width_record is None:
            status = "candidate_widths_missing"
            note = "Imola centreline exists in V361, but no trustworthy left/right track-width profile is supplied; V178 also rejected its telemetry alignment."
        elif telemetry_row is not None:
            status = "candidate_raw_telemetry_gate_passed"
            note = "V178 synchronized GPS/car_data quality gate passed; V136 circuit-portion alignment and V393 duel validation are still required."
        elif telemetry_status == "rejected_alignment":
            status = "candidate_alignment_rejected"
            note = "V178 GPS-to-geometry alignment failed its 10 m gate; do not use for duel geometry until the layout/source is corrected."
        else:
            status = "candidate_not_telemetry_audited"
            note = "Source centreline, widths and direction exist, but no accepted synchronized GPS/car_data alignment is available in V178."
        quality[gp] = TrackGeometryQualityV396(
            gp, source_version[gp], source_file[gp], len(raw_points),
            source_length, reference_length, delta_pct, width_record is not None,
            max_coordinate_error, direction, str(orientation_row["source_order_status"]),
            telemetry_status, telemetry_rmse, mean_coverage, status, note,
        )
        geometries[gp] = TrackGeometryV393(circuit_length, tuple(track_points))

    return quality, geometries, source_commits


def audit_full_calendar_track_geometry_v396() -> tuple[TrackGeometryQualityV396, ...]:
    """Return all 18 source, width, direction, length and telemetry quality records."""
    quality, _, _ = _load_all_v396()
    return tuple(quality[gp] for gp in OFFICIAL_GPS_V396)


def load_track_geometry_v396(
    official_gp: str, *, allow_research_candidate: bool = False,
) -> LoadedTrackGeometryV396:
    """Load a geometry for pilot or explicit research use; never bypass layout rejection."""
    quality, geometries, commits = _load_all_v396()
    if official_gp not in quality:
        raise ValueError(f"V396 unknown official Grand Prix: {official_gp}")
    record = quality[official_gp]
    if record.geometry_status == "rejected_length_mismatch":
        raise ValueError(f"V396 refuses mismatched layout for {official_gp}: {record.quality_note}")
    if record.geometry_status != "pilot_accepted" and not allow_research_candidate:
        raise ValueError(
            f"V396 refuses non-pilot geometry for {official_gp}; "
            "set allow_research_candidate=True for offline research only."
        )
    return LoadedTrackGeometryV396(
        official_gp, geometries[official_gp], record, commits[official_gp]
    )


__all__ = [
    "OFFICIAL_GPS_V396", "TrackGeometryQualityV396", "LoadedTrackGeometryV396",
    "audit_full_calendar_track_geometry_v396", "load_track_geometry_v396",
]
