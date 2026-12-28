"""V293 — deterministic, internally generated race temperature profiles.

The game does not require external weather feeds. Explicit temperatures supplied
by a caller remain authoritative; otherwise V293 generates reproducible air and
track temperatures for each official Grand Prix from the season name and GP.
These are game-simulation inputs, not claims about historical observed weather.
"""
from __future__ import annotations

import hashlib
import random
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

# Broad fictional game-climate envelopes by venue; values are design ranges,
# not measured climate records. Each entry is (air min/max, track min/max).
_CLIMATE = {
    "Abu Dhabi": ((22.0, 31.0), (27.0, 43.0)),
    "Mexico": ((12.0, 24.0), (18.0, 39.0)),
    "Canada": ((13.0, 27.0), (18.0, 42.0)),
    "Brazil": ((18.0, 30.0), (22.0, 44.0)),
    "Australia": ((14.0, 27.0), (19.0, 43.0)),
    "Great Britain": ((10.0, 23.0), (14.0, 39.0)),
    "Italy": ((13.0, 29.0), (18.0, 47.0)),
    "Spain": ((15.0, 30.0), (20.0, 48.0)),
    "Austria": ((9.0, 25.0), (14.0, 41.0)),
    "Germany": ((10.0, 27.0), (15.0, 43.0)),
    "Netherlands": ((11.0, 23.0), (15.0, 38.0)),
    "Japan": ((12.0, 28.0), (17.0, 45.0)),
    "Belgium": ((8.0, 22.0), (12.0, 36.0)),
    "Bahrain": ((19.0, 31.0), (25.0, 45.0)),
    "USA": ((12.0, 29.0), (18.0, 47.0)),
    "China": ((10.0, 25.0), (15.0, 41.0)),
}

def _venue_key(gp: str) -> str:
    folded = gp.casefold()
    if "abu dhabi" in folded: return "Abu Dhabi"
    if "mexico" in folded: return "Mexico"
    if "canada" in folded: return "Canada"
    if "brazil" in folded: return "Brazil"
    if "australia" in folded: return "Australia"
    if "britain" in folded or "silverstone" in folded: return "Great Britain"
    if "monza" in folded or "imola" in folded or "italy" in folded: return "Italy"
    if "spain" in folded or "barcelona" in folded or "espagne" in folded: return "Spain"
    if "austria" in folded or "autriche" in folded: return "Austria"
    if "germany" in folded or "hockenheim" in folded or "nürburgring" in folded or "nurburgring" in folded: return "Germany"
    if "netherlands" in folded or "zandvoort" in folded: return "Netherlands"
    if "japan" in folded or "suzuka" in folded or "japon" in folded: return "Japan"
    if "spa" in folded or "belgium" in folded or "belgique" in folded: return "Belgium"
    if "bahrain" in folded or "sakhir" in folded or "bahreïn" in folded: return "Bahrain"
    if "usa" in folded or "austin" in folded or "états-unis" in folded: return "USA"
    if "china" in folded or "shanghai" in folded or "chine" in folded: return "China"
    raise ValueError(f"V293 has no generated climate envelope for official GP {gp!r}")

def generate_weather_for_gp_v293(gp: str, season_name: str) -> dict[str, Any]:
    """Generate one reproducible temperature pair for an official GP."""
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V293 unknown official Grand Prix: {gp!r}")
    if not isinstance(season_name, str) or not season_name.strip():
        raise ValueError("V293 requires a non-empty season_name for reproducible weather")
    air_range, track_range = _CLIMATE[_venue_key(gp)]
    digest = hashlib.sha256(f"V293|{season_name.strip()}|{gp}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))
    air = round(rng.uniform(*air_range), 1)
    track = round(max(air + 3.0, rng.uniform(*track_range)), 1)
    return {
        "air_temp_c": air,
        "track_temp_c": track,
        "weather_source": {
            "provider": "V293_internal_generator",
            "season_name": season_name.strip(),
            "gp": gp,
            "seed_policy": "sha256_season_name_and_official_gp",
            "climate_profile": _venue_key(gp),
            "is_observed_weather": False,
        },
    }

def bind_generated_weather_v293(payload: Any) -> dict[str, Any]:
    """Fill only absent weather pairs; preserve explicit pairs and payload data."""
    if not isinstance(payload, dict):
        raise ValueError("V293 requires a season payload object")
    result = dict(payload)
    rounds = result.get("rounds")
    if not isinstance(rounds, list):
        return result
    season_name = result.get("season_name")
    copied = []
    for row in rounds:
        if not isinstance(row, dict):
            copied.append(row)
            continue
        item = dict(row)
        has_air, has_track = "air_temp_c" in item, "track_temp_c" in item
        if has_air != has_track:
            raise ValueError(f"V293 {item.get('gp', 'round')} must provide both air_temp_c and track_temp_c")
        if not has_air:
            generated = generate_weather_for_gp_v293(item.get("gp"), season_name)
            item.update({k: generated[k] for k in ("air_temp_c", "track_temp_c", "weather_source")})
        copied.append(item)
    result["rounds"] = copied
    result["weather_policy"] = "V293_internal_deterministic_generation"
    return result

__all__ = ["generate_weather_for_gp_v293", "bind_generated_weather_v293"]
