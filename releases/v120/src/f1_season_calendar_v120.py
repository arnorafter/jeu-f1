"""V120: ordered 18-round season calendar and standings progression.
The module accepts the user's chosen circuit order; it never invents a calendar
sequence. Existing 10/6/4/3/2/1 scoring is delegated unchanged to V113.
"""
from __future__ import annotations
from copy import deepcopy
from typing import Any, Mapping, Sequence
from f1_championship_v113 import build_championship_v113

GAME_CIRCUITS_18 = (
    "yas_marina", "hermanos_rodriguez", "gilles_villeneuve", "interlagos",
    "albert_park", "silverstone", "monza", "imola", "barcelona_catalunya",
    "red_bull_ring", "hockenheimring", "nurburgring", "zandvoort", "suzuka",
    "spa_francorchamps", "sakhir", "austin_cota", "shanghai",
)

def create_season_calendar_v120(season_id: str, schedule: Sequence[str]) -> dict:
    if not isinstance(season_id, str) or not season_id.strip():
        raise ValueError("season_id is required")
    if not isinstance(schedule, (list, tuple)) or len(schedule) != 18:
        raise ValueError("A season must contain exactly 18 scheduled rounds")
    if any(not isinstance(x, str) or not x for x in schedule):
        raise ValueError("Every scheduled circuit must have a non-empty ID")
    if len(set(schedule)) != 18:
        raise ValueError("A circuit may appear only once in the 18-round season")
    if set(schedule) != set(GAME_CIRCUITS_18):
        missing = sorted(set(GAME_CIRCUITS_18) - set(schedule))
        extra = sorted(set(schedule) - set(GAME_CIRCUITS_18))
        raise ValueError(f"Schedule must contain the 18 validated circuits; missing={missing}, extra={extra}")
    return {
        "version": "V120", "season_id": season_id.strip(),
        "schedule": [{"round": i, "circuit_id": circuit, "status": "PENDING"}
                     for i, circuit in enumerate(schedule, 1)],
        "completed_results": [], "status": "NOT_STARTED", "next_round": 1,
        "rules_contract": {"calendar_order_invented": False, "points_changed": False,
                           "driver_or_team_evolution_added": False, "round_count": 18},
    }

def _validate_race_result(result: Mapping[str, Any]) -> list[dict]:
    rows = result.get("final_standings")
    if not isinstance(rows, list) or len(rows) != 18:
        raise ValueError("Each round requires exactly 18 final standings")
    clean=[]; seen_cars=set(); seen_drivers=set(); seen_positions=set()
    for row in rows:
        if not isinstance(row, Mapping): raise ValueError("Invalid final-standing row")
        car,driver,team,pos=row.get("car_id"),row.get("driver"),row.get("team"),row.get("position")
        if not all(isinstance(x,str) and x.strip() for x in (car,driver,team)):
            raise ValueError("Every final-standing row needs car_id, driver and team")
        if not isinstance(pos,int) or isinstance(pos,bool) or not 1<=pos<=18:
            raise ValueError("Final positions must be integers 1..18")
        if car in seen_cars or driver in seen_drivers or pos in seen_positions:
            raise ValueError("Duplicate car, driver or final position")
        seen_cars.add(car);seen_drivers.add(driver);seen_positions.add(pos)
        clean.append({"car_id":car,"driver":driver,"team":team,"position":pos})
    if seen_positions != set(range(1,19)): raise ValueError("Final positions 1..18 must be complete")
    return sorted(clean,key=lambda x:x["position"])

def record_round_v120(season: Mapping[str, Any], round_number: int, circuit_id: str,
                      race_result: Mapping[str, Any]) -> dict:
    state=deepcopy(dict(season))
    if state.get("version")!="V120": raise ValueError("Unsupported season calendar version")
    if state.get("status")=="COMPLETED": raise ValueError("Season is already complete")
    if round_number != state.get("next_round"):
        raise ValueError("Rounds must be recorded sequentially; skipped rounds are not allowed")
    if not 1<=round_number<=18: raise ValueError("Round number must be 1..18")
    expected=state["schedule"][round_number-1]["circuit_id"]
    if circuit_id != expected: raise ValueError(f"Round {round_number} is {expected}, not {circuit_id}")
    standings=_validate_race_result(race_result)
    record={"round":round_number,"circuit_id":circuit_id,"final_standings":standings}
    state["completed_results"].append(record)
    state["schedule"][round_number-1]["status"]="COMPLETED"
    state["next_round"]=round_number+1 if round_number<18 else None
    state["status"]="COMPLETED" if round_number==18 else "IN_PROGRESS"
    return state

def get_season_standings_v120(season: Mapping[str, Any]) -> dict:
    if season.get("version")!="V120": raise ValueError("Unsupported season calendar version")
    if not season.get("completed_results"):
        return {"race_count":0,"driver_standings":[],"constructor_standings":[],
                "scoring_system":"10-6-4-3-2-1"}
    return build_championship_v113(season["completed_results"])

def get_next_round_v120(season: Mapping[str, Any]) -> dict | None:
    if season.get("version")!="V120": raise ValueError("Unsupported season calendar version")
    n=season.get("next_round")
    return None if n is None else dict(season["schedule"][n-1])

__all__=["GAME_CIRCUITS_18","create_season_calendar_v120","record_round_v120",
         "get_season_standings_v120","get_next_round_v120"]
