"""V348 — full-distance controlled wet-weather matrix using official V272 lap counts."""
from __future__ import annotations
from typing import Any, Mapping
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V346.wet_weather_scenario_matrix_v346 import build_wet_weather_scenario_matrix_v346
VERSION = "V348"

class OfficialDistanceWeatherMatrixErrorV348(ValueError):
    """Invalid official-distance weather matrix input."""

def build_official_distance_wet_weather_matrix_v348(
    *, seed: int | str, circuit_drainage_by_gp: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Run all four V346 profiles at the official reference lap count for each GP."""
    references = {gp: get_official_race_distance_v272(gp) for gp in OFFICIAL_GPS}
    race_laps = {gp: references[gp]["race_laps"] for gp in OFFICIAL_GPS}
    race_distance = {gp: references[gp]["race_distance_km"] for gp in OFFICIAL_GPS}
    if set(race_laps) != set(OFFICIAL_GPS) or any(type(v) is not int or v < 1 for v in race_laps.values()):
        raise OfficialDistanceWeatherMatrixErrorV348("V272 official race lap references are incomplete")
    if circuit_drainage_by_gp is not None and set(circuit_drainage_by_gp) != set(OFFICIAL_GPS):
        raise OfficialDistanceWeatherMatrixErrorV348("drainage map must contain exactly the 18 official GPs")
    matrix = build_wet_weather_scenario_matrix_v346(
        seed=seed, race_laps_by_gp=race_laps, circuit_drainage_by_gp=circuit_drainage_by_gp,
    )
    if matrix["case_count"] != 72 or matrix["gp_count"] != 18:
        raise OfficialDistanceWeatherMatrixErrorV348("V346 did not return the expected 72 cases")
    for gp in OFFICIAL_GPS:
        for profile, report in matrix["reports_by_gp"][gp].items():
            if report.get("race_laps") != race_laps[gp] or report.get("lap_count") != race_laps[gp]:
                raise OfficialDistanceWeatherMatrixErrorV348(f"{gp}/{profile}: lap count mismatch")
    return {
        "version": VERSION, "source_version": "V346", "race_distance_source": "V272",
        "official_gp_order": list(OFFICIAL_GPS), "race_laps_by_gp": race_laps,
        "race_distance_km_by_gp": race_distance,
        "reference_year_by_gp": {gp: references[gp]["reference_year"] for gp in OFFICIAL_GPS},
        "gp_count": 18, "profile_count": 4, "case_count": 72,
        "scenario_matrix": matrix, "full_official_reference_distances_used": True,
        "research_only": True, "production_race_engine_modified": False,
        "approved_v255_windows_modified": False, "research_coefficients_promoted_to_game_rules": False,
    }

__all__ = ["VERSION", "OfficialDistanceWeatherMatrixErrorV348",
           "build_official_distance_wet_weather_matrix_v348"]
