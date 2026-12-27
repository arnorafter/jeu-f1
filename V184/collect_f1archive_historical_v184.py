#!/usr/bin/env python3
"""Fetch and align six historical qualifying laps per missing circuit.

Raw F1Archive samples are processed in memory only. The output contains derived
quality metrics and provenance, never raw telemetry arrays or sample rows.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
import time
from pathlib import Path
from typing import Any
import numpy as np
import requests
from scipy.spatial import cKDTree

BASE="https://f1archive.org/api/v1"
SESSIONS=[
    {"circuit":"Hockenheim","year":2018,"event":"german","session":"qualifying","geometry":"V184/geometry_sources/Hockenheim.csv","reference_length_m":4569.2},
    {"circuit":"Nürburgring","year":2020,"event":"eifel","session":"qualifying","geometry":"V184/geometry_sources/Nuerburgring.csv","reference_length_m":5144.1},
]
MAX_INDEX_STEP_M=1.0
MAX_RMSE_M=10.0
MIN_COVERAGE_PCT=95.0
MIN_DIRECTION_PCT=95.0

def rows_from(payload):
    if isinstance(payload,list):
        return payload
    if isinstance(payload,dict):
        for key in ("laps","rows","data","results","items","samples"):
            if isinstance(payload.get(key),list):
                return payload[key]
    return []

def get_json(client,url,params=None):
    response=client.get(url,params=params,timeout=60)
    response.raise_for_status()
    time.sleep(0.08)
    return response.json()

def select_six_best_laps(results_payload,laps_payload):
    results=rows_from(results_payload)
    laps=rows_from(laps_payload)
    top=sorted(
        [r for r in results if r.get("position") is not None and r.get("driver_number") is not None],
        key=lambda r:int(r["position"])
    )[:6]
    selected=[]
    for result in top:
        driver=str(result["driver_number"])
        candidates=[
            lap for lap in laps
            if str(lap.get("driver"))==driver
            and lap.get("lap_time_ns") is not None
            and lap.get("is_accurate") is True
            and not lap.get("deleted",False)
            and lap.get("pit_in_ns") is None
            and lap.get("pit_out_ns") is None
            and str(lap.get("track_status","1"))=="1"
            and lap.get("start_ns") is not None
            and lap.get("end_ns") is not None
        ]
        if not candidates:
            selected.append({"driver":driver,"position":result["position"],"status":"NO_VALID_GREEN_LAP"})
            continue
        best=min(candidates,key=lambda row:int(row["lap_time_ns"]))
        selected.append({
            "driver":driver,"abbreviation":result.get("abbreviation"),
            "position":int(result["position"]),"lap":int(best["lap"]),
            "lap_time_s":int(best["lap_time_ns"])/1e9,
            "start_ns":int(best["start_ns"]),"end_ns":int(best["end_ns"]),
            "is_accurate":bool(best["is_accurate"]),"track_status":str(best.get("track_status","")),
        })
    return selected

def read_centerline(path):
    points=[]
    with Path(path).open(newline="",encoding="utf-8") as handle:
        for row in csv.reader(line for line in handle if not line.startswith("#")):
            if row:
                points.append([float(row[0]),float(row[1])])
    points=np.asarray(points,dtype=float)
    if len(points)<3:
        raise ValueError(f"Too few geometry points: {path}")
    return points

def kabsch(source,target):
    source_center=source.mean(axis=0)
    target_center=target.mean(axis=0)
    x=source-source_center
    y=target-target_center
    u,_,vt=np.linalg.svd(x.T@y)
    correction=np.eye(2)
    correction[-1,-1]=np.linalg.det(u@vt)
    rotation=u@correction@vt
    translation=target_center-source_center@rotation
    return rotation,translation

def prepare_polyline_index(centerline,max_step_m=MAX_INDEX_STEP_M):
    a=centerline
    b=np.roll(centerline,-1,axis=0)
    vectors=b-a
    segment_lengths=np.linalg.norm(vectors,axis=1)
    cumulative=np.r_[0.0,np.cumsum(segment_lengths[:-1])]
    dense_points,dense_segment_ids=[],[]
    for segment_id,(start,end,length) in enumerate(zip(a,b,segment_lengths)):
        parts=max(1,int(np.ceil(float(length)/max_step_m)))
        for part in range(parts):
            dense_points.append(start+(end-start)*(part/parts))
            dense_segment_ids.append(segment_id)
    dense_points=np.asarray(dense_points,dtype=float)
    return {
        "tree":cKDTree(dense_points),"dense_segment_ids":np.asarray(dense_segment_ids,dtype=int),
        "a":a,"vectors":vectors,"segment_lengths":segment_lengths,
        "segment_lengths_sq":segment_lengths**2,"cumulative":cumulative,
        "total_length":float(segment_lengths.sum()),"segment_count":len(a),
    }

def nearest_points_on_polyline(points,index):
    _,nearest_dense=index["tree"].query(points,k=1)
    base=index["dense_segment_ids"][nearest_dense]
    offsets=np.array([-2,-1,0,1,2],dtype=int)
    candidates=(base[:,None]+offsets[None,:])%index["segment_count"]
    starts=index["a"][candidates]
    vectors=index["vectors"][candidates]
    relative=points[:,None,:]-starts
    denom=index["segment_lengths_sq"][candidates]
    fraction=np.clip(np.sum(relative*vectors,axis=2)/np.maximum(denom,1e-12),0.0,1.0)
    projections=starts+fraction[:,:,None]*vectors
    distances=np.linalg.norm(points[:,None,:]-projections,axis=2)
    chosen=np.argmin(distances,axis=1)
    rows=np.arange(len(points))
    segment=candidates[rows,chosen]
    t=fraction[rows,chosen]
    nearest=projections[rows,chosen]
    exact=distances[rows,chosen]
    progress=np.mod(index["cumulative"][segment]+t*index["segment_lengths"][segment],index["total_length"])
    return exact,nearest,progress

def align_gps(points,centerline,index):
    if len(points)<20:
        raise ValueError(f"Only {len(points)} position samples")
    best=None
    for degrees in range(0,360,45):
        angle=np.deg2rad(degrees)
        r0=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        transformed=(points-points.mean(axis=0))@r0+centerline.mean(axis=0)
        previous=float("inf")
        for _ in range(25):
            d,q,_=nearest_points_on_polyline(transformed,index)
            keep=d<=np.quantile(d,0.85)
            rotation,translation=kabsch(points[keep],q[keep])
            transformed=points@rotation+translation
            d,q,s=nearest_points_on_polyline(transformed,index)
            trimmed=np.sort(d)[:max(5,int(0.85*len(d)))]
            score=float(np.sqrt(np.mean(trimmed**2)))
            if abs(previous-score)<1e-5:
                break
            previous=score
        d,q,s=nearest_points_on_polyline(transformed,index)
        trimmed=np.sort(d)[:max(5,int(0.85*len(d)))]
        score=float(np.sqrt(np.mean(trimmed**2)))
        if best is None or score<best[0]:
            best=(score,d,s)
    _,d,s=best
    sorted_s=np.sort(s)
    gaps=np.diff(np.r_[sorted_s,sorted_s[0]+index["total_length"]])
    coverage=100*(1-float(np.max(gaps))/index["total_length"])
    delta=np.diff(s)
    forward=np.mod(delta,index["total_length"])
    backward=np.mod(-delta,index["total_length"])
    direction=100*max(float(np.mean(forward<index["total_length"]/2)),float(np.mean(backward<index["total_length"]/2)))
    return {
        "alignment_rmse_m":float(np.sqrt(np.mean(d**2))),
        "median_distance_m":float(np.median(d)),
        "p95_distance_m":float(np.quantile(d,0.95)),
        "centerline_coverage_pct":float(coverage),
        "direction_consistency_pct":float(direction),
    }

def path_length(x,y):
    points=np.column_stack([np.asarray(x,dtype=float),np.asarray(y,dtype=float)])
    if len(points)<2:
        return 0.0
    return float(np.linalg.norm(np.diff(points,axis=0),axis=1).sum())

def infer_coordinate_scale(median_raw_ratio):
    if 0.8 <= median_raw_ratio <= 1.2:
        return 1.0
    if 8.0 <= median_raw_ratio <= 12.0:
        return 0.1
    return None

def extract_driver_series(payload,driver):
    drivers=payload.get("drivers",{}) if isinstance(payload,dict) else {}
    series=drivers.get(str(driver)) if isinstance(drivers,dict) else None
    if not isinstance(series,dict):
        raise ValueError(f"Driver {driver} missing from API response")
    return series

def collect_lap(client,base,lap,centerline,index):
    driver=lap["driver"]; start=lap["start_ns"]; end=lap["end_ns"]
    car_payload=get_json(client,base+"/telemetry",{
        "drivers":driver,"from_ns":start,"to_ns":end,"channels":"speed,throttle,brake"
    })
    pos_payload=get_json(client,base+"/positions",{"from_ns":start,"to_ns":end})
    car=extract_driver_series(car_payload,driver)
    pos=extract_driver_series(pos_payload,driver)
    car_ts=np.asarray(car.get("ts_ns",[]),dtype=np.int64)
    pos_ts=np.asarray(pos.get("ts_ns",[]),dtype=np.int64)
    x=np.asarray(pos.get("x",[]),dtype=float)
    y=np.asarray(pos.get("y",[]),dtype=float)
    if not (len(pos_ts)==len(x)==len(y)):
        raise ValueError("Position arrays have inconsistent lengths")
    raw_length=path_length(x,y)
    duration_s=(end-start)/1e9
    common_s=max(0.0,(min(int(np.max(car_ts)),int(np.max(pos_ts)))-max(int(np.min(car_ts)),int(np.min(pos_ts))))/1e9) if len(car_ts) and len(pos_ts) else 0.0
    coverage_pct=100*common_s/duration_s if duration_s>0 else 0.0
    return {
        "driver":driver,"abbreviation":lap.get("abbreviation"),"position":lap["position"],
        "lap":lap["lap"],"lap_time_s":round(lap["lap_time_s"],3),
        "car_data_samples":int(len(car_ts)),"position_samples":int(len(pos_ts)),
        "common_time_coverage_pct":round(coverage_pct,3),
        "raw_position_path_length":raw_length,
        "raw_path_length_ratio":raw_length/float(np.linalg.norm(np.diff(np.vstack([centerline,centerline[0]]),axis=0),axis=1).sum()),
        "car_data_time_range_ns":[int(car_ts[0]),int(car_ts[-1])] if len(car_ts) else None,
        "position_time_range_ns":[int(pos_ts[0]),int(pos_ts[-1])] if len(pos_ts) else None,
        "_raw_xy":np.column_stack([x,y]),
        "_car_channels":{
            "speed":np.asarray(car.get("speed",[]),dtype=float),
            "throttle":np.asarray(car.get("throttle",[]),dtype=float),
            "brake":np.asarray(car.get("brake",[]),dtype=float),
        }
    }

def process_session(spec,client,repo_root):
    base=f"{BASE}/sessions/{spec['year']}/{spec['event']}/{spec['session']}"
    centerline=read_centerline(repo_root/spec["geometry"])
    index=prepare_polyline_index(centerline)
    reference_length=float(np.linalg.norm(np.diff(np.vstack([centerline,centerline[0]]),axis=0),axis=1).sum())
    results=get_json(client,base+"/results")
    laps=get_json(client,base+"/laps")
    selected=select_six_best_laps(results,laps)
    collected=[]
    for lap in selected:
        if lap.get("lap") is None:
            continue
        collected.append(collect_lap(client,base,lap,centerline,index))
    ratios=[x["raw_path_length_ratio"] for x in collected]
    median_ratio=float(np.median(ratios)) if ratios else 0.0
    scale=infer_coordinate_scale(median_ratio)
    for row in collected:
        if scale is not None:
            points=row.pop("_raw_xy")*scale
            metrics=align_gps(points,centerline,index)
            row.update({key:round(value,3) for key,value in metrics.items()})
            row["scaled_path_length_ratio"]=round(row["raw_path_length_ratio"]*scale,4)
            row["status"]="pass" if (
                len(points)>=100
                and row["car_data_samples"]>=200
                and row["scaled_path_length_ratio"]>=0.8
                and row["scaled_path_length_ratio"]<=1.2
                and metrics["alignment_rmse_m"]<MAX_RMSE_M
                and metrics["centerline_coverage_pct"]>=MIN_COVERAGE_PCT
                and metrics["direction_consistency_pct"]>=MIN_DIRECTION_PCT
                and row["common_time_coverage_pct"]>=95.0
            ) else "review"
        else:
            row.pop("_raw_xy",None)
            row["status"]="blocked_unknown_coordinate_scale"
        row.pop("_car_channels",None)
    session_status="pass" if len(collected)==6 and all(x["status"]=="pass" for x in collected) else "review"
    return {
        "circuit":spec["circuit"],"year":spec["year"],"event":spec["event"],
        "session":spec["session"],"geometry_source":spec["geometry"],
        "reference_length_m":round(reference_length,3),
        "selected_laps":selected,
        "coordinate_scale_to_meters":scale,
        "median_raw_path_length_ratio":round(median_ratio,4),
        "lap_metrics":collected,
        "status":session_status,
    }

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo-root",default=".")
    parser.add_argument("--output-dir",default="artifacts/v184_historical_alignment")
    args=parser.parse_args()
    repo_root=Path(args.repo_root)
    output=Path(args.output_dir)
    output.mkdir(parents=True,exist_ok=True)
    client=requests.Session()
    client.headers.update({"User-Agent":"jeu-f1-derived-telemetry-analysis/1.0","Accept":"application/json"})
    sessions=[]
    for spec in SESSIONS:
        try:
            sessions.append(process_session(spec,client,repo_root))
        except Exception as exc:
            sessions.append({"circuit":spec["circuit"],"year":spec["year"],"status":"failed","error":f"{type(exc).__name__}: {exc}"})
    report={
        "version":"V184-HISTORICAL-ALIGNMENT",
        "source":"F1Archive public read-only API",
        "source_notice":"Raw car and position samples are processed in memory only and are not written to disk or uploaded. Only derived lap-level quality metrics are retained.",
        "sessions":sessions,
        "pass_sessions":sum(x.get("status")=="pass" for x in sessions),
        "required_sessions":len(SESSIONS),
        "all_sessions_pass":all(x.get("status")=="pass" for x in sessions),
        "game_driver_scores_used":False,"pilot_seconds_calculated":False,
        "coefficients_modified":False,"qualification_characteristic_started":False,
    }
    (output/"v184_historical_alignment_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0 if report["all_sessions_pass"] else 1

if __name__=="__main__":
    raise SystemExit(main())
