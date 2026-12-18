"""V120: factual race report assembled from V115/V112 weekend outputs."""
from __future__ import annotations
from collections import defaultdict, Counter
from typing import Any, Mapping
from f1_championship_v113 import POINTS_BY_POSITION

def generate_race_report_v120(weekend: Mapping[str, Any], *, circuit_id: str,
                              circuit_name: str | None = None) -> dict:
    qualifying=weekend.get("qualifying",{}).get("classification")
    race=weekend.get("race",{})
    final=race.get("final_standings")
    if not isinstance(qualifying,list) or len(qualifying)!=18:
        raise ValueError("Race report requires the complete 18-driver qualifying classification")
    if not isinstance(final,list) or len(final)!=18:
        raise ValueError("Race report requires the complete 18-driver final classification")
    qmap={r.get("car_id"):r for r in qualifying}
    if len(qmap)!=18: raise ValueError("Qualifying classification contains duplicate cars")
    seen=set(); race_rows=[]; team_points=defaultdict(int); points_rows=[]
    for row in final:
        car=row.get("car_id"); pos=row.get("position")
        if car not in qmap or car in seen or not isinstance(pos,int) or not 1<=pos<=18:
            raise ValueError("Race result identities/positions do not match qualifying")
        seen.add(car)
        points=POINTS_BY_POSITION.get(pos,0)
        team=row.get("team");driver=row.get("driver")
        team_points[team]+=points
        points_rows.append({"position":pos,"driver":driver,"team":team,"points":points})
        qpos=qmap[car].get("position")
        if not isinstance(qpos,int): raise ValueError("Qualifying positions are required")
        race_rows.append({"position":pos,"car_id":car,"driver":driver,"team":team,
                          "qualifying_position":qpos,"positions_gained":qpos-pos,
                          "points":points,"gap_to_leader_s":row.get("gap_to_leader_s")})
    if seen!=set(qmap): raise ValueError("Qualifying and race fields must contain the same 18 cars")
    race_rows.sort(key=lambda x:x["position"])
    points_rows.sort(key=lambda x:x["position"])
    pit_events=race.get("pit_events",[])
    pit_by_car=defaultdict(list)
    for event in pit_events:
        pit_by_car[event.get("car_id")].append({"lap":event.get("lap"),"reason":event.get("reason"),
            "compound_fitted":event.get("compound_fitted"),"tyre_change_s":event.get("tyre_change_s"),
            "pit_lane_loss_s":event.get("pit_lane_loss_s"),"total_loss_s":event.get("total_loss_s")})
    strategy_rows=[{"car_id":car,"stops":len(stops),"events":stops} for car,stops in pit_by_car.items()]
    strategy_rows.sort(key=lambda x:x["car_id"])
    tactics=race.get("tactical_decisions",[])
    modes=Counter(x.get("mode") for x in tactics if x.get("mode"))
    sc_laps=sorted({x.get("lap") for x in tactics if x.get("race_control_state")=="SAFETY_CAR"})
    gains=sorted(race_rows,key=lambda x:(-x["positions_gained"],x["position"]))
    losses=sorted(race_rows,key=lambda x:(x["positions_gained"],x["position"]))
    champion=weekend.get("championship",{})
    return {
      "version":"V120","circuit_id":circuit_id,"circuit_name":circuit_name or circuit_id,
      "race_laps":race.get("race_laps"),"winner":race_rows[0],"podium":race_rows[:3],
      "classification":race_rows,"top_six_points":points_rows[:6],
      "constructor_race_points":[{"team":team,"points":pts} for team,pts in team_points.items()],
      "position_changes":{"most_gained":gains[0],"most_lost":losses[0],
        "definition":"Net position change from qualifying to finish; not an overtaking-event count."},
      "pit_strategy":{"cars_with_stops":strategy_rows,"total_stops":len(pit_events)},
      "race_control":{"safety_car_laps":sc_laps,"virtual_safety_car_supported":False},
      "tactical_mode_counts":dict(sorted(modes.items())),
      "championship_after_race":{"race_count":champion.get("race_count"),
        "driver_top_three":champion.get("driver_standings",[])[:3],
        "constructor_standings":champion.get("constructor_standings",[])},
      "report_contract":{"official_points_10_6_4_3_2_1":True,"fastest_lap_claimed":False,
        "overtaking_events_invented":False,"penalties_invented":False,"tie_break_invented":False},
    }

__all__=["generate_race_report_v120"]
