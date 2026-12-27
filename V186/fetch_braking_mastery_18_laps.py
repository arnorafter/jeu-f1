from __future__ import annotations
import csv, json, re, sys, time
from datetime import datetime, timedelta
from pathlib import Path
import requests

BASE="https://api.openf1.org/v1"
SPECS={
 "Bahrain":[
  (16,"2024-03-01T16:38:38.918000+00:00",89.165,335),
  (1,"2024-03-01T16:59:09.939000+00:00",89.179,344),
  (63,"2024-03-01T16:58:54.111000+00:00",89.485,344),
  (55,"2024-03-01T16:59:32.678000+00:00",89.507,347),
  (11,"2024-03-01T16:59:39.962000+00:00",89.537,349),
  (14,"2024-03-01T16:55:21.490000+00:00",89.542,344)],
 "Silverstone":[
  (63,"2024-07-06T15:08:48.984000+00:00",85.819,322),
  (44,"2024-07-06T15:08:37.366000+00:00",85.990,333),
  (4,"2024-07-06T15:00:21.699000+00:00",86.030,320),
  (1,"2024-07-06T15:08:25.755000+00:00",86.203,325),
  (81,"2024-07-06T15:00:09.356000+00:00",86.237,322),
  (27,"2024-07-06T15:08:16.833000+00:00",86.338,325)],
 "Spa":[
  (1,"2024-07-27T14:51:26.347000+00:00",113.159,420),
  (16,"2024-07-27T14:58:36.369000+00:00",113.754,418),
  (11,"2024-07-27T14:51:14.858000+00:00",113.765,417),
  (44,"2024-07-27T14:54:40.054000+00:00",113.835,424),
  (4,"2024-07-27T14:54:59.817000+00:00",113.981,430),
  (81,"2024-07-27T14:50:22.266000+00:00",114.027,427)]
}
ALIASES={
 "Bahrain":("bahrain","sakhir"),
 "Silverstone":("silverstone","britishgrandprix"),
 "Spa":("spafrancorchamps","belgiangrandprix")
}
def norm(s): return re.sub(r"[^a-z0-9]","",str(s or "").lower())
def get_json(endpoint,params):
    for attempt in range(7):
        r=requests.get(BASE+"/"+endpoint,params=params,headers={"User-Agent":"jeu-f1-v186-braking-mastery/1.0"},timeout=180)
        if r.status_code==429 or r.status_code>=500:
            time.sleep(max(float(r.headers.get("Retry-After",0) or 0),2*(attempt+1))); continue
        r.raise_for_status()
        data=r.json()
        if not isinstance(data,list): raise ValueError(f"{endpoint} returned non-list")
        return data
    raise RuntimeError(f"retries exhausted: {endpoint} {params}")
def resolve_sessions():
    sessions=get_json("sessions",{"year":2024,"session_name":"Qualifying"})
    out={}
    for target,aliases in ALIASES.items():
        matches=[]
        for s in sessions:
            blob=norm(" ".join(str(s.get(k,"")) for k in ("meeting_name","location","circuit_short_name")))
            if any(a in blob for a in aliases): matches.append(s)
        if len(matches)!=1:
            raise RuntimeError(f"{target}: expected exactly one qualifying session, found {len(matches)}: {matches}")
        out[target]=matches[0]
    return out
def parse_ts(x): return datetime.fromisoformat(str(x).replace("Z","+00:00")).timestamp()
def event_metrics(rows):
    # Break on long gaps and split the pedal trace into positive-brake events.
    rows=sorted(rows,key=lambda x:parse_ts(x["date"]))
    ts=[parse_ts(x["date"]) for x in rows]
    brake=[float(x["brake"]) for x in rows]
    events=[]; i=0
    while i<len(rows):
        if brake[i]<=0: i+=1; continue
        start=i; end=i
        while end+1<len(rows) and brake[end+1]>0 and ts[end+1]-ts[end]<=0.75:
            end+=1
        lo=max(0,start-1); hi=min(len(rows),end+2)
        vals=brake[lo:hi]
        if len(vals)>=5 and max(vals)>0:
            peak=max(vals); peak_i=vals.index(peak)
            if 0<peak_i<len(vals)-1:
                tv=sum(abs(b-a) for a,b in zip(vals,vals[1:]))
                expected=2*(max(vals)-min(vals))
                osc=max(0,tv-expected)/expected if expected>0 else 0
                rel=vals[peak_i:]
                steps=[b-a for a,b in zip(rel,rel[1:])]
                monot=sum(d<=0 for d in steps)/len(steps) if steps else 0
                events.append({"start":rows[lo]["date"],"end":rows[hi-1]["date"],
                               "samples":len(vals),"peak_brake_pct":peak,
                               "pedal_oscillation_index":osc,
                               "release_monotonicity":monot})
        i=end+1
    return events
def main():
    outdir=Path("V186/raw_braking_mastery_18_laps")
    outdir.mkdir(parents=True,exist_ok=True)
    sessions=resolve_sessions()
    report={"source":"OpenF1 public historical API","session_type":"Qualifying",
            "method":{"event":"contiguous brake>0 samples; split at gaps >0.75s; one sample context before/after",
                      "metrics":["pedal_oscillation_index","release_monotonicity"],
                      "peak_pressure":"reported only as context, never scored",
                      "no_lap_time_coefficient":True},
            "circuits":[],"laps":[]}
    all_raw={}
    for circuit, laps in SPECS.items():
        sess=sessions[circuit]
        csum={"circuit":circuit,"session_key":sess["session_key"],"session":sess,
              "laps":0,"raw_samples":0,"events":0}
        for driver,start,duration,expected in laps:
            end=(datetime.fromisoformat(start)+timedelta(seconds=duration)).isoformat()
            rows=get_json("car_data",{"session_key":sess["session_key"],"driver_number":driver,"date>":start,"date<":end})
            rows.sort(key=lambda x:parse_ts(x["date"]))
            events=event_metrics(rows)
            key=f"{circuit}_driver{driver}_{start}"
            all_raw[key]={"circuit":circuit,"driver_number":driver,"date_start":start,
                          "lap_duration_s":duration,"expected_samples_from_prior_extract":expected,
                          "samples":rows}
            osc=[e["pedal_oscillation_index"] for e in events]
            rel=[e["release_monotonicity"] for e in events]
            result={"circuit":circuit,"driver_number":driver,"date_start":start,
                    "lap_duration_s":duration,"expected_samples":expected,"actual_samples":len(rows),
                    "sample_count_match":len(rows)==expected,"event_count":len(events),
                    "mean_oscillation_index":sum(osc)/len(osc) if osc else None,
                    "median_oscillation_index":sorted(osc)[len(osc)//2] if osc else None,
                    "mean_release_monotonicity":sum(rel)/len(rel) if rel else None,
                    "events":events}
            report["laps"].append(result)
            csum["laps"]+=1; csum["raw_samples"]+=len(rows); csum["events"]+=len(events)
            print(f"{circuit} driver {driver}: samples={len(rows)} expected={expected} events={len(events)}",flush=True)
        group=[x for x in report["laps"] if x["circuit"]==circuit]
        report["circuits"].append({**csum,
          "sample_count_matches":sum(x["sample_count_match"] for x in group),
          "mean_oscillation_index":sum(x["mean_oscillation_index"] for x in group if x["mean_oscillation_index"] is not None)/max(1,sum(x["mean_oscillation_index"] is not None for x in group)),
          "mean_release_monotonicity":sum(x["mean_release_monotonicity"] for x in group if x["mean_release_monotonicity"] is not None)/max(1,sum(x["mean_release_monotonicity"] is not None for x in group))})
    report["summary"]={"laps":len(report["laps"]),"laps_with_data":sum(x["actual_samples"]>0 for x in report["laps"]),
      "sample_count_matches":sum(x["sample_count_match"] for x in report["laps"]),
      "raw_samples":sum(x["actual_samples"] for x in report["laps"]),
      "braking_events":sum(x["event_count"] for x in report["laps"]),
      "no_data_laps":[x for x in report["laps"] if x["actual_samples"]==0]}
    (outdir/"raw_car_data_18_laps.json").write_text(json.dumps(all_raw,ensure_ascii=False),encoding="utf-8")
    (outdir/"braking_mastery_18_laps.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    with (outdir/"braking_mastery_18_laps.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["circuit","driver_number","date_start","expected_samples","actual_samples","sample_count_match","event_count","mean_oscillation_index","median_oscillation_index","mean_release_monotonicity"])
        w.writeheader()
        for row in report["laps"]: w.writerow({k:row.get(k) for k in w.fieldnames})
    print(json.dumps(report["summary"],indent=2),flush=True)
    if report["summary"]["laps_with_data"]!=18: raise RuntimeError("Not all 18 witness laps returned telemetry")
if __name__=="__main__": main()
