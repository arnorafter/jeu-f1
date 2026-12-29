"""V316: raw GPS/car_data temporal coverage diagnostics for V183 archives.

Reads the original compressed CSV files from the V183 ZIP layout. It reports
per-lap timestamp quality and GPS coverage without inventing projected geometry
or promoting any six-feature distances.
"""
from __future__ import annotations
import argparse, csv, gzip, io, json, zipfile
from datetime import datetime
from pathlib import Path
from statistics import median

def _timestamp(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()

def _read_csv_gz(archive: zipfile.ZipFile, member: str) -> list[dict]:
    with gzip.GzipFile(fileobj=io.BytesIO(archive.read(member))) as stream:
        return list(csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig")))

def _series(rows: list[dict]) -> dict:
    if not rows:
        return {"count":0,"valid_count":0,"duplicate_count":0,"non_monotonic_count":0,
                "start":None,"end":None,"duration_s":0.0,"max_gap_s":0.0,"median_gap_s":0.0}
    values=[]
    invalid=0
    for row in rows:
        try: values.append(_timestamp(row["date"]))
        except (KeyError,TypeError,ValueError): invalid+=1
    ordered=sorted(values)
    diffs=[b-a for a,b in zip(values,values[1:])]
    positive=[x for x in diffs if x>0]
    return {
        "count":len(rows),"valid_count":len(values),"invalid_timestamp_count":invalid,
        "duplicate_count":len(values)-len(set(values)),
        "non_monotonic_count":sum(x<0 for x in diffs),
        "start":min(values) if values else None,"end":max(values) if values else None,
        "duration_s":round(max(values)-min(values),6) if values else 0.0,
        "max_gap_s":round(max(positive),6) if positive else 0.0,
        "median_gap_s":round(median(positive),6) if positive else 0.0,
    }

def _valid_times(rows: list[dict]) -> list[float]:
    values=[]
    for row in rows:
        try: values.append(_timestamp(row["date"]))
        except (KeyError,TypeError,ValueError): pass
    return values

def audit_lap(car_rows: list[dict], gps_rows: list[dict], member: str) -> dict:
    car=_series(car_rows);gps=_series(gps_rows)
    car_times=_valid_times(car_rows);gps_times=_valid_times(gps_rows)
    if car_times and gps_times:
        g0,g1=min(gps_times),max(gps_times)
        outside=sum(t<g0 or t>g1 for t in car_times)
        overlap=max(0.0,min(car["end"],gps["end"])-max(car["start"],gps["start"]))
        union=max(car["end"],gps["end"])-min(car["start"],gps["start"])
        coverage=100.0*overlap/union if union>0 else 100.0
        left=max(0.0,g0-car["start"]);right=max(0.0,car["end"]-g1)
    else:
        outside=len(car_rows);coverage=0.0;left=right=0.0
    return {
        "member":member,"car_data":car,"gps":gps,
        "car_samples_outside_gps_coverage":outside,
        "car_outside_share_pct":round(100.0*outside/max(1,car["valid_count"]),3),
        "car_gps_overlap_pct_of_union":round(coverage,3),
        "car_before_gps_start_s":round(left,6),
        "car_after_gps_end_s":round(right,6),
        "requires_review":bool(outside or car["duplicate_count"] or gps["duplicate_count"] or
                               car["non_monotonic_count"] or gps["non_monotonic_count"]),
    }

def audit_archive(zip_path: str) -> dict:
    results=[]
    with zipfile.ZipFile(zip_path) as archive:
        members=archive.namelist()
        gps_members=sorted(x for x in members if x.endswith("/location.csv.gz") and "/driver_" in x)
        for gps_member in gps_members:
            lap_dir=gps_member.rsplit("/",1)[0]
            car_member=lap_dir+"/car_data.csv.gz"
            if car_member not in members:
                results.append({"member":gps_member,"error":"missing car_data.csv.gz","requires_review":True})
                continue
            results.append(audit_lap(_read_csv_gz(archive,car_member),
                                     _read_csv_gz(archive,gps_member),gps_member))
    reviewed=sum(bool(x.get("requires_review")) for x in results)
    return {
        "version":"V316","archive":Path(zip_path).name,
        "gps_laps_found":len(results),"laps_requiring_review":reviewed,
        "laps_missing_car_data":sum("error" in x for x in results),
        "laps":results,
        "diagnostic_only":True,"geometry_projection_performed":False,
        "six_feature_distances_modified":False,"pilot_scores_modified":False,
        "v4_coefficients_modified":False,"game_rules_modified":False,
    }

def validate_result(result: dict) -> None:
    if result["gps_laps_found"] != len(result["laps"]):
        raise ValueError("Lap inventory count mismatch")
    for lap in result["laps"]:
        if "error" in lap: continue
        if lap["car_samples_outside_gps_coverage"] < 0:
            raise ValueError("Negative out-of-coverage count")
        if not 0 <= lap["car_outside_share_pct"] <= 100:
            raise ValueError("Invalid out-of-coverage percentage")
        if not 0 <= lap["car_gps_overlap_pct_of_union"] <= 100:
            raise ValueError("Invalid overlap percentage")
    if not result["diagnostic_only"] or result["geometry_projection_performed"]:
        raise ValueError("V316 must remain a temporal diagnostic only")
    if any(result[k] for k in ("six_feature_distances_modified","pilot_scores_modified",
                               "v4_coefficients_modified","game_rules_modified")):
        raise ValueError("V316 must not modify game calibration")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--zip",required=True)
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    result=audit_archive(args.zip);validate_result(result)
    Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({"laps":result["gps_laps_found"],
                      "laps_requiring_review":result["laps_requiring_review"],
                      "missing_car_data":result["laps_missing_car_data"]},ensure_ascii=False))

if __name__=="__main__": main()
