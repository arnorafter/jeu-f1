"""V113: aggregate race results into driver and constructor championships.
Uses the validated 10/6/4/3/2/1 allocation; no sprint/fastest-lap points or
new tie-break rules are introduced.
"""
from __future__ import annotations
from typing import Iterable, Mapping, Any

POINTS_BY_POSITION = {1: 10, 2: 6, 3: 4, 4: 3, 5: 2, 6: 1}

def build_championship_v113(race_results: Iterable[Mapping[str, Any]]) -> dict:
    races=list(race_results)
    if not races: raise ValueError("At least one completed race result is required")
    drivers={};constructors={};race_summaries=[]
    for race_no,race in enumerate(races,1):
        rows=race.get("final_standings")
        if not isinstance(rows,list) or len(rows)!=18: raise ValueError(f"Race {race_no}: exactly 18 final standings are required")
        seen_ids=set();seen_drivers=set();seen_positions=set();scored=[]
        for row in rows:
            if not isinstance(row,Mapping): raise ValueError(f"Race {race_no}: invalid standings row")
            car_id,driver,team,position=row.get("car_id"),row.get("driver"),row.get("team"),row.get("position")
            if not all(isinstance(x,str) and x.strip() for x in (car_id,driver,team)): raise ValueError("car_id, driver and team are required")
            if not isinstance(position,int) or isinstance(position,bool) or not 1<=position<=18: raise ValueError("Positions must be integers 1..18")
            if car_id in seen_ids or driver in seen_drivers or position in seen_positions: raise ValueError("Duplicate car, driver or position")
            seen_ids.add(car_id);seen_drivers.add(driver);seen_positions.add(position)
            scored.append((position,driver,team,car_id,POINTS_BY_POSITION.get(position,0)))
        if seen_positions!=set(range(1,19)): raise ValueError("Positions 1 through 18 must be complete")
        scored.sort(key=lambda x:x[0])
        for position,driver,team,car_id,points in scored:
            d=drivers.setdefault(driver,{"driver":driver,"team":team,"points":0,"wins":0,"race_points":[]})
            if d["team"]!=team: raise ValueError(f"Driver {driver} changes team within the supplied championship")
            d["points"]+=points;d["wins"]+=int(position==1);d["race_points"].append(points)
            c=constructors.setdefault(team,{"team":team,"points":0,"race_points":[]})
            c["points"]+=points;c["race_points"].append(points)
        race_summaries.append({"race":race_no,"scoring_positions":[{"position":p,"driver":d,"team":t,"car_id":cid,"points":pts} for p,d,t,cid,pts in scored if pts]})
    def table(entries):
        ordered=sorted(entries.values(),key=lambda x:-x["points"]);last=None;rank=0
        for i,row in enumerate(ordered,1):
            if row["points"]!=last:rank=i;last=row["points"]
            row["rank"]=rank
        return ordered
    return {"version":"V113","race_count":len(races),"scoring_system":"10-6-4-3-2-1",
      "points_by_position":dict(POINTS_BY_POSITION),"driver_standings":table(drivers),
      "constructor_standings":table(constructors),"race_summaries":race_summaries,
      "rules_contract":{"points_changed":False,"sprint_points":False,"fastest_lap_points":False,
       "drop_scores":False,"new_tiebreak_rules":False,"ties_share_rank":True,"circuits_required":False}}

__all__=["build_championship_v113","POINTS_BY_POSITION"]
