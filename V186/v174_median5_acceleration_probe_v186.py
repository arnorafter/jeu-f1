"""V186 audit 13: exact V174 five-sample median-speed smoothing candidate.

This is source-derived from V174's surviving implementation. It is not proof
that V178 reused the same implementation; this script reports only raw
positive-acceleration/throttle diagnostics, without geometry masks.
"""
from __future__ import annotations
import argparse, csv, gzip, json
from pathlib import Path
import numpy as np


def audit_lap(path: Path) -> dict:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    from datetime import datetime
    t = np.asarray([datetime.fromisoformat(r["date"].replace("Z","+00:00")).timestamp() for r in rows])
    v = np.asarray([float(r["speed"])/3.6 for r in rows])
    throttle = np.asarray([float(r["throttle"]) for r in rows])
    dt = np.diff(t)
    distance = (v[:-1]+v[1:])*0.5*dt
    valid = (dt>0)&(dt<=0.75)
    smoothed = np.asarray([
        np.median(v[max(0,i-2):min(len(v),i+3)]) for i in range(len(v))
    ])
    acceleration = np.gradient(smoothed,t)
    interval_acc=(acceleration[:-1]+acceleration[1:])*0.5
    mean_throttle=(throttle[:-1]+throttle[1:])*0.5
    return {
        "lap":path.parent.name,
        "valid_distance_m":round(float(distance[valid].sum()),1),
        "positive_accel_throttle60_m":round(float(distance[valid&(interval_acc>0)&(mean_throttle>=60)].sum()),1),
        "positive_accel_throttle95_m":round(float(distance[valid&(interval_acc>0)&(mean_throttle>=95)].sum()),1),
    }


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--raw-root",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result={"version":"V186 diagnostic 13","method":"V174 exact code pattern: rolling median of 5 speed samples, then np.gradient on actual timestamps","v178_reuse_proven":False,"circuits":{}}
    for c in ("canada","japan","austria"):
        laps=[audit_lap(x) for x in sorted((a.raw_root/c).glob("driver_*_lap_*/car_data.csv.gz"))]
        if len(laps)!=6: raise ValueError(f"{c}: expected six witness laps")
        result["circuits"][c]={"laps":laps,"valid_distance_m":round(sum(x["valid_distance_m"] for x in laps),1),"positive_accel_throttle60_m":round(sum(x["positive_accel_throttle60_m"] for x in laps),1),"positive_accel_throttle95_m":round(sum(x["positive_accel_throttle95_m"] for x in laps),1)}
    result["limitations"]=["No GPS projection or 250m/120m post-corner masks are applied.","These are candidate intervals, not six-feature volumes.","The V174 code is an earlier implementation clue, not proof of V178's exact numerical method."]
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({c:v for c,v in result["circuits"].items()},indent=2))
if __name__=="__main__": main()
