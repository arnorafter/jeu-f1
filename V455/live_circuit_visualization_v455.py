"""V455 — full-grid circuit visual positions for the live race screen.

The 18 dots are a visual projection of V101 progress_laps onto the selected
circuit centreline. They are for race-following display only; they are not
within-lap telemetry and must never be used for duel geometry or stewarding.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Mapping, Sequence

from V396.full_calendar_track_geometry_v396 import _load_all_v396


TEAM_COLOURS_V455 = {
    "ferrari": "#E8002D",
    "mclaren": "#FF8700",
    "mercedes": "#27F4D2",
    "force india": "#F596C8",
    "williams": "#64C4FF",
    "red bull": "#3671C6",
    "benetton": "#00A19B",
}


def load_circuit_visual_track_v455(gp: str) -> dict[str, Any]:
    """Load the selected GP centreline for display without promoting its quality."""
    if not isinstance(gp, str) or not gp.strip():
        raise ValueError("V455 requires a Grand Prix name")
    quality, geometries, _ = _load_all_v396()
    if gp not in geometries:
        raise ValueError(f"V455 has no centreline for {gp}")
    geometry = geometries[gp]
    return {
        "gp": gp,
        "circuit_length_m": geometry.circuit_length_m,
        "points": tuple({
            "distance_m": float(point.distance_m),
            "x_m": float(point.x_m),
            "y_m": float(point.y_m),
        } for point in geometry.points),
        "geometry_status": quality[gp].geometry_status,
        "visual_only": True,
        "source": "V396_SOURCE_CENTRELINE_VISUAL_ONLY",
    }


def _point_at_distance_v455(points: Sequence[Mapping[str, float]],
                            circuit_length_m: float, distance_m: float) -> tuple[float, float]:
    d = distance_m % circuit_length_m
    for index, first in enumerate(points):
        second = points[(index + 1) % len(points)]
        start = float(first["distance_m"])
        end = (float(second["distance_m"]) if index + 1 < len(points)
               else circuit_length_m)
        if start <= d <= end:
            ratio = (d - start) / max(end - start, 1e-9)
            return (
                float(first["x_m"]) + ratio * (float(second["x_m"]) - float(first["x_m"])),
                float(first["y_m"]) + ratio * (float(second["y_m"]) - float(first["y_m"])),
            )
    raise ValueError("V455 could not interpolate a car onto the circuit centreline")


def build_circuit_visual_state_v455(
    track: Mapping[str, Any], standings: Sequence[Any],
) -> dict[str, Any]:
    """Project all 18 V101 progress fractions to coloured visual circuit markers."""
    points = tuple(track["points"])
    length = float(track["circuit_length_m"])
    if not isfinite(length) or length <= 0:
        raise ValueError("V455 circuit length must be finite and positive")
    if len(points) < 2:
        raise ValueError("V455 circuit centreline requires at least two points")
    distances = []
    for point in points:
        values = tuple(float(point[key]) for key in ("distance_m", "x_m", "y_m"))
        if not all(isfinite(value) for value in values):
            raise ValueError("V455 circuit centreline coordinates must be finite")
        distances.append(values[0])
    if distances[0] < 0 or distances[-1] >= length or any(
        current <= previous for previous, current in zip(distances, distances[1:])
    ):
        raise ValueError("V455 circuit centreline distances must be strictly increasing within the lap")
    if len(standings) != 18:
        raise ValueError("V455 live circuit view requires all 18 cars")
    car_ids = [str(row.car_id if hasattr(row, "car_id") else row["car_id"])
               for row in standings]
    if any(not car_id for car_id in car_ids) or len(set(car_ids)) != 18:
        raise ValueError("V455 live circuit view requires 18 unique non-empty car IDs")
    cars = []
    for row in standings:
        progress_laps = float(row.progress_laps if hasattr(row, "progress_laps")
                              else row["progress_laps"])
        if not isfinite(progress_laps):
            raise ValueError("V455 progress_laps values must be finite")
        fraction = progress_laps % 1.0
        distance = fraction * length
        x, y = _point_at_distance_v455(points, length, distance)
        team = str(row.team if hasattr(row, "team") else row["team"])
        colour = next((value for key, value in TEAM_COLOURS_V455.items()
                       if key in team.lower()), "#FFFFFF")
        cars.append({
            "car_id": str(row.car_id if hasattr(row, "car_id") else row["car_id"]),
            "driver": str(row.driver if hasattr(row, "driver") else row["driver"]),
            "team": team, "team_colour": colour,
            "position": int(row.position if hasattr(row, "position") else row["position"]),
            "progress_laps": progress_laps,
            "lap_fraction": fraction, "distance_m": distance,
            "x_m": x, "y_m": y,
        })
    return {
        "gp": track["gp"], "circuit_length_m": length,
        "track_points": list(points), "cars": cars,
        "geometry_status": track["geometry_status"],
        "visual_only": True,
        "position_source": "V101_PROGRESS_LAPS_PROJECTED_ON_V396_CENTRELINE",
    }


__all__ = [
    "TEAM_COLOURS_V455", "load_circuit_visual_track_v455",
    "build_circuit_visual_state_v455",
]
