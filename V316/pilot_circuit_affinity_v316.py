"""V316 — validated per-driver, per-circuit affinity contribution."""
from __future__ import annotations
import json
from dataclasses import replace
from math import isfinite
from pathlib import Path
from typing import Any, Sequence
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115

VERSION = "V316"
# Source workbook category labels are mapped to signed tenths of a second.
BARÈME = {-2: 0.30, -1: 0.15, 0: 0.0, 1: -0.15, 2: -0.30}
CIRCUIT_ALIASES = {"Mexique": "Mexico", "Brésil": "Brazil", "Australie": "Australia"}
DATA_PATH = Path(__file__).with_name("pilot_circuit_affinity_v316.json")
CIRCUIT_LENGTHS_M = {item["gp"]: float(item["lap_length_m"]) for item in load_simplified_circuit_geometry_v115()}


def circuit_lap_length_m_v316(gp: str) -> float:
    if gp not in CIRCUIT_LENGTHS_M:
        raise ValueError(f"V316 has no validated geometry length for {gp!r}")
    return CIRCUIT_LENGTHS_M[gp]


def calculate_affinity_rate_s_per_meter_v316(driver: str, gp: str, *, matrix=None) -> float:
    return calculate_affinity_delta_v316(driver, gp, matrix=matrix) / circuit_lap_length_m_v316(gp)


def load_affinity_matrix_v316(path: Path | None = None) -> dict[str, dict[str, int]]:
    try:
        raw = json.loads((path or DATA_PATH).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"V316 cannot load the committed affinity matrix: {exc}") from exc
    if not isinstance(raw, dict) or raw.get("version") != VERSION:
        raise ValueError("V316 affinity data has an unsupported version")
    circuits, drivers = raw.get("circuits"), raw.get("drivers")
    if circuits != list(OFFICIAL_GPS):
        raise ValueError("V316 circuit order must match the 18 official Grand Prix")
    if not isinstance(drivers, dict) or len(drivers) != 18:
        raise ValueError("V316 requires exactly 18 drivers")
    expected = {-2: 3, -1: 3, 0: 6, 1: 3, 2: 3}
    result = {}
    from collections import Counter
    for driver, values in drivers.items():
        if not isinstance(driver, str) or not driver.strip() or not isinstance(values, list) or len(values) != 18:
            raise ValueError(f"V316 invalid 18-circuit record for {driver!r}")
        if any(type(value) is not int or value not in BARÈME for value in values):
            raise ValueError(f"V316 invalid affinity category code for {driver}")
        if Counter(values) != expected:
            raise ValueError(f"V316 category distribution is invalid for {driver}")
        result[driver] = dict(zip(circuits, values))
    return result


def calculate_affinity_delta_v316(driver: str, gp: str, *, matrix=None) -> float:
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V316 unknown official Grand Prix: {gp!r}")
    source = matrix if matrix is not None else load_affinity_matrix_v316()
    if driver not in source or gp not in source[driver]:
        raise ValueError(f"V316 missing affinity for {driver}/{gp}")
    return BARÈME[source[driver][gp]]


def apply_circuit_affinity_to_grid_v316(cars: Sequence[Any], gp: str, *, matrix=None):
    """Add each driver's signed affinity once to the prepared base lap time."""
    if gp not in OFFICIAL_GPS or not isinstance(cars, (tuple, list)) or len(cars) != 18:
        raise ValueError("V316 requires an official GP and exactly 18 prepared cars")
    source = matrix if matrix is not None else load_affinity_matrix_v316()
    if len(source) != 18:
        raise ValueError("V316 requires the complete 18-driver matrix")
    lap_length_m = circuit_lap_length_m_v316(gp)
    output, report, seen = [], [], set()
    for car in cars:
        driver = getattr(getattr(car, "profile", None), "driver", None)
        if not isinstance(driver, str) or driver not in source or driver in seen:
            raise ValueError("V316 requires 18 unique official drivers")
        seen.add(driver)
        base = getattr(car, "base_lap_time_s", None)
        if isinstance(base, bool) or not isinstance(base, (int, float)) or not isfinite(base):
            raise ValueError(f"V316 invalid base lap time for {driver}")
        code = source[driver].get(gp)
        if type(code) is not int or code not in BARÈME:
            raise ValueError(f"V316 missing affinity for {driver}/{gp}")
        delta = BARÈME[code]
        rate = delta / lap_length_m
        output.append(replace(car, circuit_affinity_delta_s_per_meter=rate, circuit_affinity_lap_length_m=lap_length_m))
        report.append({"driver": driver, "gp": gp, "category_code": code,
                       "affinity_delta_s_per_lap": delta, "circuit_lap_length_m": lap_length_m,
                       "affinity_delta_s_per_meter": rate, "base_lap_time_s": float(base)})
    return tuple(output), {"version": VERSION, "applied": True,
        "applied_once_as_distance_rate": True, "per_lap_effect": True,
        "barème_reference_s_per_lap": dict(BARÈME), "circuit_lap_length_m": lap_length_m,
        "gp": gp, "driver_count": len(seen),
        "source": "validated 324-pair V18 affinity matrix", "drivers": report}


__all__ = ["VERSION", "BARÈME", "CIRCUIT_ALIASES", "load_affinity_matrix_v316",
           "calculate_affinity_delta_v316", "circuit_lap_length_m_v316",
           "calculate_affinity_rate_s_per_meter_v316", "apply_circuit_affinity_to_grid_v316"]
