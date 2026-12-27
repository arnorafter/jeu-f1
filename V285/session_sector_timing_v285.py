"""V285 — three ordered timing sectors from the committed circuit geometry.

Sector boundaries are modelled at one-third and two-thirds of circuit distance.
They are provisional timing sectors, not claimed FIA timing-loop coordinates.
The model uses the existing V132 category-speed references and preserves the
exact lap total; Q1/Q2 driver deltas are applied proportionally to sector time.
"""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V284.qualifying_sector_timing_v284 import qualifying_lap_delta_v284

VERSION = "V285"
SECTOR_NAMES = ("S1", "S2", "S3")
SUPPORTED_SESSIONS = ("FP1", "FP2", "FP3", "Q1", "Q2", "Q3", "RACE")


@lru_cache(maxsize=18)
def build_sector_reference_v285(gp: str) -> dict[str, Any]:
    """Build three equal-distance sector shares for any of the 18 official circuits."""
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V285 unknown official Grand Prix: {gp!r}")
    geometry = load_detailed_portion_geometry_v132()
    references = load_base_chrono_reference_v130()
    portions = geometry["portions_by_gp"].get(gp)
    if not portions:
        raise ValueError(f"V285 missing ordered geometric portions for {gp}")
    speeds = references["method"]["segment_speed_reference_kmh"]
    total_distance = math.fsum(float(row["length_m"]) for row in portions)
    if not math.isfinite(total_distance) or total_distance <= 0:
        raise ValueError(f"V285 invalid total circuit distance for {gp}")
    boundaries = (0.0, total_distance / 3.0, 2.0 * total_distance / 3.0, total_distance)
    raw_times = [0.0, 0.0, 0.0]
    sector_distances = [0.0, 0.0, 0.0]
    cursor = 0.0
    for portion in portions:
        length = float(portion["length_m"])
        segment = portion["segment"]
        speed = speeds.get(segment)
        if not isinstance(speed, (int, float)) or not math.isfinite(speed) or speed <= 0:
            raise ValueError(f"V285 missing provisional speed for {gp} segment {segment!r}")
        start, end = cursor, cursor + length
        for index in range(3):
            overlap = max(0.0, min(end, boundaries[index + 1]) - max(start, boundaries[index]))
            if overlap:
                sector_distances[index] += overlap
                raw_times[index] += overlap / (float(speed) / 3.6)
        cursor = end
    raw_total = math.fsum(raw_times)
    if raw_total <= 0 or any(value <= 0 for value in raw_times):
        raise ValueError(f"V285 could not derive three positive sector references for {gp}")
    shares = [value / raw_total for value in raw_times]
    if abs(math.fsum(shares) - 1.0) > 1e-12:
        raise RuntimeError(f"V285 sector shares do not sum to one for {gp}")
    return {
        "version": VERSION,
        "gp": gp,
        "sector_names": list(SECTOR_NAMES),
        "sector_distance_m": [round(value, 3) for value in sector_distances],
        "sector_shares": [round(value, 12) for value in shares],
        "total_distance_m": round(total_distance, 3),
        "sector_boundary_method": "equal_thirds_of_ordered_circuit_distance",
        "sector_speed_source": "V132 provisional category speed references",
        "status": "MODELLED_PROVISIONAL_NOT_OFFICIAL_FIA_TIMING_LOOP_COORDINATES",
    }


def calculate_three_sector_times_v285(
    gp: str, lap_time_s: float, lap_delta_s: float = 0.0,
) -> dict[str, Any]:
    """Allocate a total lap delta proportionally to the three sector durations."""
    for value, label in ((lap_time_s, "lap_time_s"), (lap_delta_s, "lap_delta_s")):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"V285 {label} must be finite")
    if lap_time_s <= 0 or lap_time_s + lap_delta_s <= 0:
        raise ValueError("V285 base and adjusted lap times must remain positive")
    reference = build_sector_reference_v285(gp)
    shares = reference["sector_shares"]
    base = [float(lap_time_s) * share for share in shares]
    deltas = [float(lap_delta_s) * share for share in shares]
    sectors = [base[i] + deltas[i] for i in range(3)]
    cumulative = [sectors[0], sectors[0] + sectors[1], math.fsum(sectors)]
    return {
        **reference,
        "base_lap_time_s": round(float(lap_time_s), 9),
        "lap_delta_s": round(float(lap_delta_s), 9),
        "sector_base_times_s": [round(value, 9) for value in base],
        "sector_deltas_s": [round(value, 9) for value in deltas],
        "sector_times_s": [round(value, 9) for value in sectors],
        "cumulative_times_s": [round(value, 9) for value in cumulative],
        "lap_time_s": round(math.fsum(sectors), 9),
    }


def build_session_sector_timing_v285(
    gp: str,
    session: str,
    base_lap_time_s: float,
    qualifying_note: int | None = None,
) -> dict[str, Any]:
    """Return three splits for FP1–FP3/Q1–Q3; rating applies only to Q1 and Q2."""
    if session not in SUPPORTED_SESSIONS:
        raise ValueError(f"V285 unsupported session: {session!r}")
    if session in ("Q1", "Q2"):
        if qualifying_note is None:
            raise ValueError("V285 Q1/Q2 requires the driver's qualifying note")
        delta = qualifying_lap_delta_v284(qualifying_note)
    else:
        delta = 0.0
    result = calculate_three_sector_times_v285(gp, base_lap_time_s, delta)
    result.update({
        "session": session,
        "qualifying_note": qualifying_note,
        "qualifying_effect_applied": session in ("Q1", "Q2"),
    })
    return result


__all__ = [
    "VERSION", "SECTOR_NAMES", "build_sector_reference_v285",
    "calculate_three_sector_times_v285", "build_session_sector_timing_v285",
]
