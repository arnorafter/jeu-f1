#!/usr/bin/env python3
"""Diagnostic-only discovery of F1Archive historical qualifying endpoints.

No raw telemetry is saved or uploaded. The report stores endpoint status,
feed availability, response schemas and a small lap-selection summary only.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import requests

BASE="https://f1archive.org/api/v1"
SESSIONS=[
    {"circuit":"Hockenheim","year":2018,"event":"german","session":"qualifying"},
    {"circuit":"Nürburgring","year":2020,"event":"eifel","session":"qualifying"},
]

def rows_from(payload):
    if isinstance(payload,list):
        return payload
    if isinstance(payload,dict):
        for key in ("laps","rows","data","results","items","samples"):
            if isinstance(payload.get(key),list):
                return payload[key]
    return []

def shape(payload):
    rows=rows_from(payload)
    return {
        "top_level_type":type(payload).__name__,
        "top_level_keys":sorted(payload.keys()) if isinstance(payload,dict) else [],
        "row_count":len(rows),
        "first_row_keys":sorted(rows[0].keys()) if rows and isinstance(rows[0],dict) else [],
        "first_rows":rows[:2] if rows and isinstance(rows[0],dict) and "samples" not in payload else [],
    }

def get_json(client,url):
    response=client.get(url,timeout=45)
    response.raise_for_status()
    return response.json(),response.status_code

def get_json_with_params(client,url,params):
    response=client.get(url,params=params,timeout=45)
    response.raise_for_status()
    return response.json(),response.status_code

def driver_series_summary(payload, driver):
    drivers=payload.get("drivers",{}) if isinstance(payload,dict) else {}
    series=drivers.get(str(driver)) if isinstance(drivers,dict) else None
    if isinstance(series,dict):
        lengths={key:len(value) for key,value in series.items() if isinstance(value,list)}
        times=series.get("ts_ns",[])
        return {
            "driver_keys":sorted(series.keys()),
            "array_lengths":lengths,
            "time_range_ns":[min(times),max(times)] if times else None,
        }
    if isinstance(series,list):
        return {
            "sample_count":len(series),
            "sample_keys":sorted(series[0].keys()) if series and isinstance(series[0],dict) else [],
        }
    return {"driver_found":False,"available_driver_keys":sorted(drivers.keys())[:30] if isinstance(drivers,dict) else []}

def lap_sample_summary(payload):
    rows=rows_from(payload)
    if not rows:
        return {"sample_count":0,"top_level_keys":sorted(payload.keys()) if isinstance(payload,dict) else []}
    keys=sorted(rows[0].keys()) if isinstance(rows[0],dict) else []
    channel_presence={}
    if isinstance(rows[0],dict):
        for key in keys:
            channel_presence[key]=sum(1 for row in rows if row.get(key) is not None)
    return {"sample_count":len(rows),"sample_keys":keys,"non_null_counts":channel_presence}

def diagnose(spec,client):
    base=f"{BASE}/sessions/{spec['year']}/{spec['event']}/{spec['session']}"
    result={**spec,"status":"FAILED","endpoints":{}}
    for name,suffix in (
        ("session",""),
        ("availability","/availability"),
        ("laps","/laps"),
        ("results","/results"),
    ):
        payload,status=get_json(client,base+suffix)
        result["endpoints"][name]={"http_status":status,**shape(payload)}
        if name=="availability":
            result["telemetry_availability"]=payload
        if name=="laps":
            result["lap_rows_shape"]=shape(payload)
            lap_rows=rows_from(payload)
        if name=="results":
            result["results_shape"]=shape(payload)
            result_rows=rows_from(payload)
    # Select one fastest valid lap for each of the six highest qualifying positions.
    top_drivers=sorted(
        [row for row in result_rows if row.get("position") is not None and row.get("driver_number") is not None],
        key=lambda row:int(row["position"])
    )[:6]
    selected=[]
    for driver_row in top_drivers:
        driver=str(driver_row["driver_number"])
        candidates=[
            row for row in lap_rows
            if str(row.get("driver"))==driver
            and row.get("lap_time_ns") is not None
            and not row.get("deleted",False)
            and row.get("pit_in_ns") is None
            and row.get("pit_out_ns") is None
        ]
        if not candidates:
            selected.append({"driver":driver,"position":driver_row["position"],"status":"NO_VALID_TIMED_LAP"})
            continue
        best=min(candidates,key=lambda row:int(row["lap_time_ns"]))
        selected.append({
            "driver":driver,
            "abbreviation":driver_row.get("abbreviation"),
            "position":driver_row["position"],
            "lap":best.get("lap"),
            "lap_time_ns":best.get("lap_time_ns"),
            "start_ns":best.get("start_ns"),
            "end_ns":best.get("end_ns"),
            "is_accurate":best.get("is_accurate"),
            "track_status":best.get("track_status"),
        })
    result["selected_best_laps"]=selected
    # Inspect the three telemetry access patterns using the first selected lap.
    chosen=next((x for x in selected if x.get("lap") is not None),None)
    if chosen:
        driver=chosen["driver"]; start=int(chosen["start_ns"]); end=int(chosen["end_ns"]); lap=int(chosen["lap"])
        car_url=f"{base}/telemetry"
        car_payload,car_status=get_json_with_params(client,car_url,{
            "drivers":driver,"from_ns":start,"to_ns":end,"channels":"speed,throttle,brake"
        })
        pos_payload,pos_status=get_json_with_params(client,f"{base}/positions",{
            "from_ns":start,"to_ns":end
        })
        lap_payload,lap_status=get_json(client,f"{base}/laps/{driver}/{lap}/telemetry")
        result["sample_lap_endpoint_shapes"]={
            "selected_driver":driver,"lap":lap,
            "car_telemetry":{"http_status":car_status,**shape(car_payload),
                "driver_series":driver_series_summary(car_payload,driver)},
            "positions":{"http_status":pos_status,**shape(pos_payload),
                "driver_series":driver_series_summary(pos_payload,driver)},
            "lap_telemetry":{"http_status":lap_status,**shape(lap_payload),
                "samples":lap_sample_summary(lap_payload)}
        }
    result["status"]="DIAGNOSED"
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="artifacts/v184_f1archive_diagnostic")
    args=parser.parse_args()
    output=Path(args.output_dir)
    output.mkdir(parents=True,exist_ok=True)
    client=requests.Session()
    client.headers.update({"User-Agent":"jeu-f1-telemetry-research/1.0","Accept":"application/json"})
    results=[]
    for spec in SESSIONS:
        try:
            results.append(diagnose(spec,client))
        except Exception as exc:
            results.append({**spec,"status":"FAILED","error":f"{type(exc).__name__}: {exc}"})
    report={
        "version":"V184-F1ARCHIVE-DIAGNOSTIC",
        "source":"F1Archive public read-only API",
        "source_notice":"No raw telemetry persisted; only schema/availability diagnostics.",
        "sessions":results,
        "all_sessions_diagnosed":all(x["status"]=="DIAGNOSED" for x in results),
        "game_driver_scores_used":False,
        "pilot_seconds_calculated":False,
        "coefficients_modified":False,
        "qualification_characteristic_started":False,
    }
    (output/"f1archive_diagnostic.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0 if report["all_sessions_diagnosed"] else 1

if __name__=="__main__":
    raise SystemExit(main())
