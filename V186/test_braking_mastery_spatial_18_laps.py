from __future__ import annotations
import csv, json, time
from datetime import datetime, timedelta
from pathlib import Path
import requests
from statistics import median

BASE="https://api.openf1.org/v1"
SPECS={
"Bahrain":[(16,"2024-03-01T16:38:38.918000+00:00",89.165),(1,"2024-03-01T16:59:09.939000+00:00",89.179),(63,"2024-03-01T16:58:54.111000+00:00",89.485),(55,"2024-03-01T16:59:32.678000+00:00",89.507),(11,"2024-03-01T16:59:39.962000+00:00",89.537),(14,"2024-03-01T16:55:21.490000+00:00",89.542)],
"Silverstone":[(63,"2024-07-06T15:08:48.984000+00:00",85.819),(44,"2024-07-06T15:08:37.366000+00:00",85.990),(4,"2024-07-06T15:00:21.699000+00:00",86.030),(1,"2024-07-06T15:08:25.755000+00:00",86.203),(81,"2024-07-06T15:00:09.356000+00:00",86.237),(27,"2024-07-06T15:08:16.833000+00:00",86.338)],
"Spa":[(1,"2024-07-27T14:51:26.347000+00:00",113.159),(16,"2024-07-27T14:58:36.369000+00:00",113.754),(11,"2024-07-27T14:51:14.858000+00:00",113.765),(44,"2024-07-27T14:54:40.054000+00:00",113.835),(4,"2024-07-27T14:54:59.817000+00:00",113.981),(81,"2024-07-27T14:50:22.266000+00:00",114.027)]}
SESSIONS={"Bahrain":9468,"Silverstone":9554,"Spa":9570}
def get(ep,p):
 for k in range(7):
  r=requests.get(BASE+"/"+ep,params=p,timeout=180)
  if r.status_code==429 or r.status_code>=500:
   time.sleep(max(2*(k+1),float(r.headers.get("Retry-After",0) or 0))); continue
  r.raise_for_status(); return r.json()
 raise RuntimeError("OpenF1 retries exhausted: "+ep)
def ts(x): return datetime.fromisoformat(x.replace("Z","+00:00")).timestamp()
def interp(points,t):
 if not points:return None
 if t<=points[0][0]:return points[0][1]
 if t>=points[-1][0]:return points[-1][1]
 lo,hi=0,len(points)-1
 while hi-lo>1:
  m=(lo+hi)//2
  if points[m][0]<=t:lo=m
  else:hi=m
 a,b=points[lo],points[hi]
 if b[0]==a[0]:return a[1]
 return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
def main():
 out=Path("V186/braking_mastery_spatial_test");out.mkdir(parents=True,exist_ok=True)
 rows_out=[];raw={}
 for circuit,laps in SPECS.items():
  sk=SESSIONS[circuit]
  for driver,start,dur in laps:
   end=(datetime.fromisoformat(start)+timedelta(seconds=dur)).isoformat()
   p={"session_key":sk,"driver_number":driver,"date>":start,"date<":end}
   car=get("car_data",p); loc=get("location",p)
   car=sorted(car,key=lambda x:ts(x["date"]));loc=sorted(loc,key=lambda x:ts(x["date"]))
   gps=[(ts(x["date"]),float(x["x"]),float(x["y"])) for x in loc if x.get("x") is not None and x.get("y") is not None]
   speed=[(ts(x["date"]),float(x["speed"])/3.6) for x in car if x.get("speed") is not None]
   brake=[(ts(x["date"]),float(x["brake"])) for x in car if x.get("brake") is not None]
   samples=[]
   for t,v in speed:
    if len(gps)<2:continue
    xy=(interp([(z[0],z[1]) for z in gps],t),interp([(z[0],z[2]) for z in gps],t))
    b=interp(brake,t)
    if xy[0] is not None:samples.append({"t":t,"v":v,"x":xy[0],"y":xy[1],"brake":b})
   # Longitudinal deceleration magnitude; jerk is compared only inside brake-active phases.
   dec=[]
   for a,b in zip(samples,samples[1:]):
    dt=b["t"]-a["t"]
    if 0.12<=dt<=0.75:
     dec.append({"t":(a["t"]+b["t"])/2,"v":(a["v"]+b["v"])/2,
                 "brake":max(a["brake"] or 0,b["brake"] or 0),
                 "decel":-(b["v"]-a["v"])/dt})
   active=[z for z in dec if z["brake"]>=50 and z["decel"]>0]
   # Robustness across three smoothing widths, centered moving median.
   vals={}
   for w in (3,5,7):
    sm=[]
    for i in range(len(active)):
     win=active[max(0,i-w//2):min(len(active),i+w//2+1)]
     sm.append(median(z["decel"] for z in win))
    jerk=[abs((sm[i]-sm[i-1])/(active[i]["t"]-active[i-1]["t"])) for i in range(1,len(sm)) if 0.12<=active[i]["t"]-active[i-1]["t"]<=0.75]
    vals[str(w)]={"median_abs_jerk_mps3":median(jerk) if jerk else None,"n":len(jerk)}
   row={"circuit":circuit,"driver_number":driver,"lap_start":start,"car_samples":len(car),"gps_samples":len(loc),
        "aligned_samples":len(samples),"brake_active_decel_samples":len(active),
        "median_braking_deceleration_mps2":median([z["decel"] for z in active]) if active else None,
        "jerk_by_window":vals}
   rows_out.append(row);raw[f"{circuit}_{driver}"]={"car_data":car,"location":loc}
   print(circuit,driver,"car",len(car),"gps",len(loc),"aligned",len(samples),"braking",len(active),flush=True)
 # Rank robustness within each circuit, not between different circuits.
 from itertools import combinations
 circuit_stats={}
 for c in SPECS:
  group=[r for r in rows_out if r["circuit"]==c]
  pair={}
  for a,b in combinations(group,2):
   for w in ("3","5","7"):
    va=a["jerk_by_window"][w]["median_abs_jerk_mps3"];vb=b["jerk_by_window"][w]["median_abs_jerk_mps3"]
    if va is not None and vb is not None:
     pair.setdefault(w,[]).append((a["driver_number"],b["driver_number"],(va>vb)-(va<vb)))
  agreements=[]
  for x,y in combinations(("3","5","7"),2):
   d1={(a,b):s for a,b,s in pair.get(x,[])};d2={(a,b):s for a,b,s in pair.get(y,[])}
   common=set(d1)&set(d2)
   agreements.append({"windows":x+"-"+y,"pairwise_order_agreement":sum(d1[k]==d2[k] for k in common)/len(common) if common else None,"pairs":len(common)})
  circuit_stats[c]={"laps":len(group),"valid_laps":sum(r["brake_active_decel_samples"]>=5 for r in group),"rank_stability":agreements}
 report={"method":"time-align GPS position with speed and binary brake channel; evaluate jerk of longitudinal deceleration only while brake>=50 and deceleration>0; median smoothing widths 3/5/7; rank stability within each circuit",
         "lap_results":rows_out,"circuit_rank_stability":circuit_stats,
         "summary":{"laps":len(rows_out),"with_gps":sum(r["gps_samples"]>0 for r in rows_out),"with_braking_decel":sum(r["brake_active_decel_samples"]>=5 for r in rows_out)}}
 (out/"braking_mastery_spatial_test.json").write_text(json.dumps(report,indent=2))
 with (out/"braking_mastery_spatial_test.csv").open("w",newline="") as f:
  w=csv.writer(f);w.writerow(["circuit","driver","car_samples","gps_samples","aligned","braking_samples","median_decel","jerk_w3","jerk_w5","jerk_w7"])
  for r in rows_out:w.writerow([r["circuit"],r["driver_number"],r["car_samples"],r["gps_samples"],r["aligned_samples"],r["brake_active_decel_samples"],r["median_braking_deceleration_mps2"]]+[r["jerk_by_window"][k]["median_abs_jerk_mps3"] for k in ("3","5","7")])
 (out/"raw_location_and_car_data.json").write_text(json.dumps(raw))
 print(json.dumps(report["summary"]),flush=True)
if __name__=="__main__":main()
