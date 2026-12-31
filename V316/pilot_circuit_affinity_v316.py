"""V316 — validated per-driver, per-circuit affinity contribution."""
from __future__ import annotations
import json
from collections.abc import Mapping
from dataclasses import replace
from math import isfinite
from pathlib import Path
from typing import Any, Sequence
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, load_official_roster_v114
VERSION = "V316"
BARÈME = {-2: 0.30, -1: 0.15, 0: 0.0, 1: -0.15, 2: -0.30}
CIRCUIT_ALIASES = {"Mexique": "Mexico", "Brésil": "Brazil", "Australie": "Australia"}
DATA_PATH = Path(__file__).with_name("pilot_circuit_affinity_v316.json")
def _validate_affinity_matrix_v316(source: Any) -> dict[str, dict[str, int]]:
    if not isinstance(source, Mapping) or len(source) != 18:
        raise ValueError("V316 requires exactly 18 driver rows")
    expected = {row["driver"] for row in load_official_roster_v114()}
    if len(expected) != 18 or set(source) != expected:
        raise ValueError("V316 driver rows must match the 18 official drivers")
    result = {}
    for driver, values in source.items():
        if isinstance(values, Mapping):
            if set(values) != set(OFFICIAL_GPS):
                raise ValueError(f"V316 requires all 18 official circuits for {driver!r}")
            ordered_values = [values[gp] for gp in OFFICIAL_GPS]
        elif isinstance(values, (list, tuple)) and len(values) == 18:
            ordered_values = list(values)
        else:
            raise ValueError(f"V316 requires 18 ordered circuit affinity values for {driver!r}")
        if any(type(value) is not int or value not in BARÈME for value in ordered_values):
            raise ValueError(f"V316 invalid affinity category code for {driver}")
        result[driver] = dict(zip(OFFICIAL_GPS, ordered_values))
    return result

def load_affinity_matrix_v316(path: Path | None = None) -> dict[str, dict[str, int]]:
    try:
        raw = json.loads((path or DATA_PATH).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"V316 cannot load the committed affinity matrix: {exc}") from exc
    if not isinstance(raw, dict) or raw.get("version") != VERSION:
        raise ValueError("V316 affinity data has an unsupported version")
    if raw.get("circuits") != list(OFFICIAL_GPS):
        raise ValueError("V316 circuit order must match the 18 official Grand Prix")
    return _validate_affinity_matrix_v316(raw.get("drivers"))

def calculate_affinity_delta_v316(driver: str, gp: str, *, matrix=None) -> float:
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V316 unknown official Grand Prix: {gp!r}")
    source = _validate_affinity_matrix_v316(matrix) if matrix is not None else load_affinity_matrix_v316()
    if driver not in source or gp not in source[driver]:
        raise ValueError(f"V316 missing affinity for {driver}/{gp}")
    return BARÈME[source[driver][gp]]

def apply_circuit_affinity_to_grid_v316(cars: Sequence[Any], gp: str, *, matrix=None):
    if gp not in OFFICIAL_GPS or not isinstance(cars, (tuple, list)) or len(cars) != 18:
        raise ValueError("V316 requires an official GP and exactly 18 prepared cars")
    source = _validate_affinity_matrix_v316(matrix) if matrix is not None else load_affinity_matrix_v316()
    output, report, seen = [], [], set()
    for car in cars:
        driver = getattr(getattr(car, "profile", None), "driver", None)
        if not isinstance(driver, str) or driver not in source or driver in seen:
            raise ValueError("V316 requires 18 unique official drivers")
        seen.add(driver)
        base = getattr(car, "base_lap_time_s", None)
        if isinstance(base, bool) or not isinstance(base, (int, float)) or not isfinite(base):
            raise ValueError(f"V316 invalid base lap time for {driver}")
        delta = BARÈME[source[driver][gp]]
        output.append(replace(car, circuit_affinity_delta_s_per_lap=delta))
        report.append({"driver": driver, "gp": gp, "category_code": source[driver][gp],
                       "affinity_gain_s_per_lap": delta, "gain_per_third_s": delta / 3.0,
                       "base_lap_time_s": float(base)})
    if seen != set(source):
        raise ValueError("V316 prepared cars do not cover the complete official driver matrix")
    return tuple(output), {"version": VERSION, "applied": True,
        "application": "three_equal_lap_thirds", "per_lap_effect": True,
        "barème_reference_gain_s_per_lap": dict(BARÈME), "gp": gp,
        "driver_count": len(seen), "source": "validated 324-pair V18 affinity matrix",
        "drivers": report}

__all__ = ["VERSION", "BARÈME", "CIRCUIT_ALIASES", "load_affinity_matrix_v316",
           "calculate_affinity_delta_v316", "apply_circuit_affinity_to_grid_v316"]
