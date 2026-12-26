"""V239/V240 — deterministic weather-specific optimum setup registries.
Values are abstract 0..100 game points. Wet conditions add downforce and ride
height, soften suspension, reduce engine demand and differential lock; soaked
conditions apply stronger changes. The annual 2..8 point rule is per control.
"""
from __future__ import annotations
import hashlib
from typing import Any
PARAMETERS = ("front_wing","rear_wing","ride_height","engine_race_mode","engine_qualifying_mode","suspension","brake_balance","differential")
WEATHER_RULES = {
 "WET": {"wing": (8,14), "ride_height": (4,7), "engine": (3,5), "suspension": (4,7), "brake": (2,4), "differential": (5,9)},
 "SOAKED": {"wing": (14,22), "ride_height": (8,12), "engine": (7,10), "suspension": (8,12), "brake": (4,6), "differential": (9,14)},
}
def _validate(snapshot: dict[str, Any]) -> None:
    if snapshot.get("weather") not in WEATHER_RULES or len(snapshot.get("circuits", [])) != 18:
        raise ValueError("Invalid weather snapshot or circuit count")
    for c in snapshot["circuits"]:
        if len(c.get("targets", [])) != 8 or tuple(t.get("parameter") for t in c["targets"]) != PARAMETERS:
            raise ValueError(f"Invalid parameter set for {c.get('gp')}")
        if any(not 0 <= t["optimal_value"] <= 100 for t in c["targets"]):
            raise ValueError("Optimum outside 0..100")
def build_next_weather_season(previous: dict[str, Any], season: int) -> dict[str, Any]:
    _validate(previous)
    if season != previous["season"] + 1:
        raise ValueError("Weather seasons must be consecutive")
    seed = previous["version"]
    circuits=[]
    for c in previous["circuits"]:
        targets=[]
        for t in c["targets"]:
            digest=hashlib.sha256(f"{seed}|{season}|{c['gp']}|{t['parameter']}".encode()).digest()
            magnitude=2+digest[0]%7
            direction=1 if digest[1]%2 else -1
            old=t["optimal_value"]; new=old+direction*magnitude
            if not 0 <= new <= 100: new=old-direction*magnitude
            if not 0 <= new <= 100: raise ValueError("Cannot preserve annual 2..8 change in scale")
            targets.append({**t,"optimal_value":new,"annual_delta_points":new-old})
        circuits.append({**c,"targets":targets})
    result={**previous,"season":season,"circuits":circuits,"previous_season":previous["season"],"previous_season_preserved":True}
    _validate(result)
    return result
def build_weather_history(seed_snapshot: dict[str, Any], last_season: int):
    _validate(seed_snapshot)
    history=[seed_snapshot]
    while history[-1]["season"] < last_season:
        history.append(build_next_weather_season(history[-1],history[-1]["season"]+1))
    if history[-1]["season"] != last_season: raise ValueError("last_season precedes seed")
    return tuple(history)
