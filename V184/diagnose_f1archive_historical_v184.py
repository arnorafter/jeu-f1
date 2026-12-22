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
        for key in ("laps","rows","data","results","items"):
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
        "first_rows":rows[:2] if rows and isinstance(rows[0],dict) else [],
    }

def get_json(client,url):
    response=client.get(url,timeout=45)
    response.raise_for_status()
    return response.json(),response.status_code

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
        if name=="results":
            result["results_shape"]=shape(payload)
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
