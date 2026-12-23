"""V186 synchronized braking replay: quarantine isolated non-forward GPS segments."""
import argparse, datetime as dt, json
import numpy as np
p=argparse.ArgumentParser()
p.add_argument("--car-data",required=True); p.add_argument("--gps-projection",required=True); p.add_argument("--output",required=True)
a=p.parse_args(); raw=json.load(open(a.car_data,encoding="utf-8")); gps=json.load(open(a.gps_projection,encoding="utf-8"))
names={"3":"Bahreïn","17":"Silverstone","24":"Belgique"}
refs={"3":{"strong":2131.468,"medium":2539.441},"17":{"strong":724.039,"medium":2380.796},"24":{"strong":1508.767,"medium":3459.883}}
tot={"strong":0.,"medium":0.}; out={}
for sh,laps in raw.items():
 c=names[sh]; out[c]=[]; ct={"strong":0.,"medium":0.}
 for j,rows in enumerate(laps):
  g=gps[c][j]; t=np.array([dt.datetime.fromisoformat(x["date"]).timestamp() for x in rows]); v=np.array([float(x["speed"])/3.6 for x in rows]); b=np.array([float(x["brake"]) for x in rows]); gt=np.asarray(g["timestamps"],float); w=np.asarray(g["wrapped_s"],float); L=float(g["centerline_length_m"])
  if len(gt)<3 or len(gt)!=len(w) or np.any(np.diff(gt)<=0):
   out[c].append({"lap_index":j+1,"status":"REJECT_GPS_TIMESTAMPS"}); continue
  d=(np.diff(w)+L/2)%L-L/2
  if np.median(d)<0:d=-d
  bad=d<=0
  # Quarantine bad projected segments and exact endpoints; never interpolate through them.
  d[bad]=0.; gs=np.r_[0.,np.cumsum(d)]
  r=np.searchsorted(gt,t,side="left"); exact=np.zeros(len(t),bool); inside=r<len(gt); exact[inside]=gt[r[inside]]==t[inside]
  inside_range=(t>=gt[0])&(t<=gt[-1]); left=np.clip(r-1,0,len(gt)-2); gap=gt[left+1]-gt[left]
  bracket=np.ones(len(t),bool); bracket[~exact]=(~bad)[left[~exact]]
  ix=np.clip(r,0,len(gt)-1); exact_bad=np.zeros(len(t),bool)
  for k in np.flatnonzero(bad): exact_bad|=exact&((ix==k)|(ix==k+1))
  okgps=inside_range&(exact|(gap<=.75))&bracket&~exact_bad
  s=np.full(len(t),np.nan); s[okgps]=np.interp(t[okgps],gt,gs)
  centers=(t[:-1]+t[1:])/2; dec=np.full(len(centers),np.nan); active=np.zeros(len(centers),bool); wok=np.zeros(len(centers),bool)
  for i,x in enumerate(centers):
   ids=np.flatnonzero((t>=x-.5)&(t<=x+.5))
   if len(ids)<2:continue
   gaps=np.diff(t[ids]); span=t[ids[-1]]-t[ids[0]]+.5*(gaps[0]+gaps[-1])
   if not(.75<=span<=1.25) or np.any(gaps>.75) or not okgps[ids].all():continue
   wok[i]=True; active[i]=np.mean(b[ids]>0)>=.5; dec[i]=-np.polyfit(t[ids],v[ids],1)[0]
  ds=np.diff(s); valid=okgps[:-1]&okgps[1:]&np.isfinite(ds)&(ds>0)&(np.diff(t)<=.75)&wok&active&(dec>0)
  strong=float(ds[valid&(dec>=22.222222)].sum()); medium=float(ds[valid&(dec<22.222222)].sum())
  ct["strong"]+=strong; ct["medium"]+=medium; tot["strong"]+=strong; tot["medium"]+=medium
  out[c].append({"lap_index":j+1,"status":"OK","gps_valid_car_samples":int(okgps.sum()),"valid_windows":int(wok.sum()),"brake_active_windows":int((wok&active).sum()),"quarantined_gps_steps":int(bad.sum()),"strong_braking_m":round(strong,3),"medium_braking_m":round(medium,3)})
 out[c+"_summary"]={"measured_m":{k:round(v,3) for k,v in ct.items()},"reference_m":refs[sh],"valid_laps":sum(x["status"]=="OK" for x in out[c])}
out["overall"]={"measured_m":{k:round(v,3) for k,v in tot.items()},"reference_m":{"strong":4364.274,"medium":8380.120},"valid_laps":sum(x["status"]=="OK" for c in names.values() for x in out[c]),"total_laps":18,"status":"EXPLORATORY_NOT_HISTORICALLY_REPRODUCED"}
json.dump(out,open(a.output,"w",encoding="utf-8"),indent=2,ensure_ascii=False); print(json.dumps(out["overall"],indent=2))
