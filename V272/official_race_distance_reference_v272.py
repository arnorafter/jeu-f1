"""V272 official recent Formula 1 race-distance references for all 18 GPs."""
from __future__ import annotations
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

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

def get_official_race_distance_v272(gp: str) -> dict[str, Any]:
    for row in build_official_race_distance_reference_v272():
        if row["gp"] == gp:
            return dict(row)
    raise ValueError(f"V272 unknown Grand Prix: {gp!r}")

__all__ = ["build_official_race_distance_reference_v272", "get_official_race_distance_v272"]
