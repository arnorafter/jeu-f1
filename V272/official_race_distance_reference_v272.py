"""V272 official recent Formula 1 race-distance references for all 18 GPs."""
from __future__ import annotations
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V116.f1_simplified_engine_inputs_v116 import build_simplified_circuit_profile_v116
from f1_race_physics_v40 import ENGINE_MODES, PhysicsConfig

# GP, circuit length km, laps, official race distance km, edition year, source URL
_RAW = [["Abu Dhabi",5.281,58,306.183,2026,"https://www.formula1.com/en/racing/2026/united-arab-emirates"],["Mexico",4.304,71,305.354,2026,"https://www.formula1.com/en/racing/2026/mexico"],["Canada",4.361,70,305.27,2026,"https://www.formula1.com/en/racing/2026/canada"],["Brazil",4.309,71,305.879,2026,"https://www.formula1.com/en/racing/2026/brazil"],["Australia",5.278,58,306.124,2026,"https://www.formula1.com/en/racing/2026/australia"],["Silverstone",5.891,52,306.198,2026,"https://www.formula1.com/en/racing/2026/great-britain"],["Monza",5.793,53,306.72,2026,"https://www.formula1.com/en/racing/2026/italy"],["Imola",4.909,63,309.049,2025,"https://www.formula1.com/en/racing/2025/emiliaromagna"],["Espagne",4.657,66,307.236,2026,"https://www.grandprix.com/races/index"],["Autriche",4.318,71,306.452,2026,"https://www.formula1.com/en/racing/2026/austria"],["Hockenheim",4.574,67,306.458,2019,"https://www.formula1.com/en/racing/2019/germany"],["Nürburgring",5.148,60,308.617,2020,"https://www.formula1.com/en/racing/2020/germany"],["Zandvoort",4.259,72,306.587,2026,"https://www.formula1.com/en/racing/2026/netherlands"],["Japon",5.807,53,307.471,2026,"https://www.formula1.com/en/racing/2026/japan"],["Belgique",7.004,44,308.052,2026,"https://www.formula1.com/en/racing/2026/belgium"],["Bahreïn",5.412,57,308.238,2025,"https://www.formula1.com/en/racing/2025/bahrain"],["États-Unis",5.513,56,308.405,2026,"https://www.formula1.com/en/racing/2026/united-states"],["Chine",5.451,56,305.066,2026,"https://www.formula1.com/en/racing/2026/china"]]

def build_official_race_distance_reference_v272() -> tuple[dict[str, Any], ...]:
    if tuple(row[0] for row in _RAW) != OFFICIAL_GPS:
        raise ValueError("V272 data must cover all 18 official GPs in calendar order")
    result = []
    for gp, length, laps, distance, year, source in _RAW:
        if not (isinstance(laps, int) and 3 <= laps <= 200 and length > 0 and distance > 0 and year >= 2019 and source.startswith("https://")):
            raise ValueError(f"V272 invalid official race reference for {gp}")
        result.append({"gp": gp, "circuit_length_km": length, "race_laps": laps, "race_distance_km": distance, "reference_year": year, "source_url": source, "source_policy": "latest_actual_F1_race_at_selected_venue"})
    return tuple(result)

def calculate_race_fuel_reference_kg_v272(gp: str, engine_mode: str = "Normal", reserve_laps: int = 2, wind_factor: float = 1.0) -> dict[str, Any]:
    """Calculate a neutral V40 reference load; not a launch-ready race fuel choice."""
    import math
    if type(reserve_laps) is not int or not 0 <= reserve_laps <= 5:
        raise ValueError("reserve_laps must be an explicit integer from 0 to 5")
    if engine_mode not in ENGINE_MODES:
        raise ValueError(f"V272 unknown V40 engine mode: {engine_mode!r}")
    if isinstance(wind_factor, bool) or not isinstance(wind_factor, (int, float)) or not math.isfinite(wind_factor) or wind_factor <= 0:
        raise ValueError("wind_factor must be positive and finite")
    reference = get_official_race_distance_v272(gp)
    circuit = build_simplified_circuit_profile_v116(gp)
    physics = PhysicsConfig()
    fuel_distance = reference["race_distance_km"] + reserve_laps * reference["circuit_length_km"]
    load_kg = physics.fuel_burn_kg_per_km * fuel_distance * circuit.engine_load_index * ENGINE_MODES[engine_mode] * wind_factor
    if not math.isfinite(load_kg) or load_kg <= 0:
        raise ValueError("V40 returned an invalid race fuel reference")
    return {
        "gp": gp,
        "fuel_reference_kg": round(load_kg, 4),
        "race_distance_km": reference["race_distance_km"],
        "reserve_laps": reserve_laps,
        "engine_mode": engine_mode,
        "engine_load_index": circuit.engine_load_index,
        "wind_factor": float(wind_factor),
        "fuel_model": "V40 fuel_burn_kg_per_km × official race distance plus explicit reserve laps × V40 engine load × engine mode × wind factor",
        "status": "neutral_reference_only_not_launch_fuel",
    }


def get_official_race_distance_v272(gp: str) -> dict[str, Any]:
    for row in build_official_race_distance_reference_v272():
        if row["gp"] == gp:
            return dict(row)
    raise ValueError(f"V272 unknown Grand Prix: {gp!r}")

__all__ = ["build_official_race_distance_reference_v272", "get_official_race_distance_v272", "calculate_race_fuel_reference_kg_v272"]
