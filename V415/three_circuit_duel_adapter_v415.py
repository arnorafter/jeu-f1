"""V415 — adapt the three V406 geographic centreline candidates to V393 duel geometry.

The adapter uses a spherical azimuthal-equidistant local projection. It deliberately
leaves track widths unset: V406 contains only global/reference widths, not
station-by-station left/right edge profiles. Results are research probes only.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from V393.track_frame_duel_geometry_v393 import TrackCentrelinePointV393, TrackGeometryV393

DATA_PATH = Path(__file__).resolve().parents[1] / "V406" / "three_missing_circuit_source_recovery_v406.json"
EARTH_RADIUS_M = 6_371_000.0
SUPPORTED_CIRCUITS = ("Abu Dhabi", "Zandvoort", "Imola")


def _project_aeqd(points_lon_lat):
    lat0 = math.radians(sum(point[1] for point in points_lon_lat[:-1]) / (len(points_lon_lat) - 1))
    lon0 = math.radians(sum(point[0] for point in points_lon_lat[:-1]) / (len(points_lon_lat) - 1))
    sin0, cos0 = math.sin(lat0), math.cos(lat0)
    projected = []
    for lon, lat in points_lon_lat:
        phi, lam = math.radians(lat), math.radians(lon)
        dlam = lam - lon0
        cos_c = max(-1.0, min(1.0, sin0 * math.sin(phi) + cos0 * math.cos(phi) * math.cos(dlam)))
        c = math.acos(cos_c)
        if c < 1e-12:
            projected.append((0.0, 0.0))
            continue
        sin_c = math.sin(c)
        k = c / sin_c
        x = EARTH_RADIUS_M * k * math.cos(phi) * math.sin(dlam)
        y = EARTH_RADIUS_M * k * (cos0 * math.sin(phi) - sin0 * math.cos(phi) * math.cos(dlam))
        projected.append((x, y))
    return tuple(projected)


def load_v406_duel_candidate_v415(circuit_name: str) -> TrackGeometryV393:
    """Load a V406 candidate as V393 geometry, with edge widths explicitly absent."""
    if circuit_name not in SUPPORTED_CIRCUITS:
        raise ValueError(f"V415 unsupported V406 circuit: {circuit_name}")
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    rows = {row["official_gp"]: row for row in payload.get("tracks", [])}
    if set(rows) != set(SUPPORTED_CIRCUITS):
        raise ValueError("V415 requires exactly the three V406 circuit records")
    row = rows[circuit_name]
    lon_lat = row.get("coordinates_lon_lat")
    if not isinstance(lon_lat, list) or len(lon_lat) < 51 or lon_lat[0] != lon_lat[-1]:
        raise ValueError(f"V415 malformed or open V406 centreline for {circuit_name}")
    projected = _project_aeqd(lon_lat)
    unique = projected[:-1]
    if len(set(unique)) != len(unique):
        raise ValueError(f"V415 duplicate projected centreline points for {circuit_name}")
    distances = [0.0]
    for first, second in zip(unique, unique[1:]):
        segment = math.hypot(second[0] - first[0], second[1] - first[1])
        if not math.isfinite(segment) or segment <= 1e-6:
            raise ValueError(f"V415 invalid centreline segment for {circuit_name}")
        distances.append(distances[-1] + segment)
    closure = math.hypot(unique[0][0] - unique[-1][0], unique[0][1] - unique[-1][1])
    if not math.isfinite(closure) or closure <= 1e-6:
        raise ValueError(f"V415 invalid closing segment for {circuit_name}")
    length = distances[-1] + closure
    declared = float(row["computed_polyline_length_m"])
    if abs(length - declared) / declared > 0.002:
        raise ValueError(f"V415 projected length differs from V406 source length for {circuit_name}")
    points = tuple(TrackCentrelinePointV393(s, x, y) for s, (x, y) in zip(distances, unique))
    return TrackGeometryV393(length, points)


__all__ = ["SUPPORTED_CIRCUITS", "load_v406_duel_candidate_v415"]
