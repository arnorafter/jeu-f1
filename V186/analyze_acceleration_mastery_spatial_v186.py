from __future__ import annotations
import json, csv, math
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.signal import medfilt

ROOT=Path("V186")
RAW=ROOT/"braking_mastery_spatial_test/raw_location_and_car_data.json"
TRACKS={"Bahrain":"Sakhir","Silverstone":"Silverstone","Spa":"Spa"}
SCALE=.1

def ts(x): return datetime.fromisoformat(x.replace("Z","+00:00")).timestamp()
def read_line(name):
    rows=[]
    with (ROOT/"reference_centerlines_tumftm"/f"{name}.csv").open() as f:
        for row in csv.reader(line for line in f if not line.startswith("#")):
            if row: rows.append([float(row[0]),float(row[1])])
    return np.asarray(rows,float)
def kabsch(a,b):
    ac,bc=a.mean(0),b.mean(0); u,_,vt=np.linalg.svd((a-ac).T@(b-bc)); c=np.eye(2); c[-1,-1]=np.linalg.det(u@vt); r=u@c@vt
    return r,bc-ac@r
def align(gps,line):
    tree=cKDTree(line); best=None
    for deg in np.arange(0,360,45):
        q=np.deg2rad(deg); r0=np.array([[np.cos(q),-np.sin(q)],[np.sin(q),np.cos(q)]])
        cur=(gps-gps.mean(0))@r0+line.mean(0)
        for _ in range(40):
            d,ix=tree.query(cur); keep=d<=np.quantile(d,.85)
            r,t=kabsch(gps[keep],line[ix[keep]]); nxt=gps@r+t
            if np.mean((nxt-cur)**2)<1e-8: cur=nxt; break
            cur=nxt
        d,_=tree.query(cur); score=np.sqrt(np.mean(np.sort(d)[:max(5,int(.85*len(d)))]**2))
        if best is None or score<best[0]: best=(score,cur)
    return best
def project(points,line):
    starts=line; ends=np.roll(line,-1,axis=0); v=ends-starts; lens=np.linalg.norm(v,axis=1); cum=np.r_[0,np.cumsum(lens)]; total=cum[-1]
    tree=cKDTree((starts+ends)/2); _,cand=tree.query(points,k=8)
    out=[]; err=[]
    for p,ids in zip(points,cand):
        rel=p-starts[ids]; frac=np.clip(np.einsum("ij,ij->i",rel,v[ids])/(lens[ids]**2),0,1)
        proj=starts[ids]+frac[:,None]*v[ids]; e=np.linalg.norm(proj-p,axis=1); k=np.argmin(e); ix=ids[k]
        out.append((cum[ix]+frac[k]*lens[ix])%total); err.append(e[k])
    return np.asarray(out),np.asarray(err),total
def main():
    raw=json.loads(RAW.read_text()); line_map={k:read_line(v) for k,v in TRACKS.items()}
    events=[]; lap_rows=[]
    for key,obj in raw.items():
        circuit=next((c for c in TRACKS if key.startswith(c+"_")),None)
        if not circuit: continue
        gps=obj["location"]; car=obj["car_data"]; line=line_map[circuit]
        gt=np.array([ts(x["date"]) for x in gps]); ct=np.array([ts(x["date"]) for x in car])
        xy=np.array([[float(x["x"]),float(x["y"])] for x in gps])*.1
        fit_score,aligned=align(xy,line); s,err,length=project(aligned,line)
        ds=(np.diff(s)+length/2)%length-length/2
        direction="forward" if np.median(ds)>0 else "reverse"
        if direction=="reverse": s=(-s)%length
        sd=np.unwrap(s*2*np.pi/length)*length/(2*np.pi)
        sd=sd-sd[0]
        if np.any(np.diff(sd)<=0):
            # Keep the spatial projection for event matching; quality gate remains in lap diagnostics.
            direction="forward_with_local_projection_noise"
        gaps=np.diff(gt); idx=np.searchsorted(gt,ct,side="right")-1
        valid=(idx>=0)&(idx<len(gt)-1)
        valid[valid.copy()] &= gaps[idx[valid]]<=.75
        valid &= (ct>=gt[0])&(ct<=gt[-1])
        cs=np.full(len(ct),np.nan)
        cs[valid]=np.interp(ct[valid],gt,sd)
        throttle=np.array([float(x["throttle"]) for x in car]); brake=np.array([float(x["brake"]) for x in car])
        speed=np.array([float(x["speed"]) for x in car]); gear=np.array([int(x["n_gear"]) for x in car]); drs=np.array([int(x.get("drs",0)) for x in car])
        # preserve original samples; median filter is diagnostic only (kernel 3)
        smooth=medfilt(throttle, kernel_size=3)
        i=1
        while i<len(car)-2:
            if not (valid[i-1] and valid[i] and valid[i+1] and throttle[i-1]<20<=throttle[i] and brake[i-1]==0 and brake[i]==0):
                i+=1; continue
            j=i+1
            # Follow the full response window to the first 95% sample.
            # Do not impose monotonic throttle here: doing so would make the
            # subsequent reversal diagnostic artificially zero by construction.
            while j<len(car) and valid[j] and ct[j]-ct[i]<=3 and smooth[j]<95:
                j+=1
            # Exclude brake-overlap events so this criterion does not absorb
            # braking behaviour already measured by the separate brake criteria.
            if j<len(car) and valid[j] and .2<=ct[j]-ct[i]<=3 and smooth[j]>=95 and np.max(brake[i-1:j+1])==0:
                vals=smooth[i-1:j+1]; reversals=int(np.sum(np.diff(vals)<-2))
                dt=ct[j]-ct[i-1]; rise=float(vals[-1]-vals[0])
                events.append({"circuit":circuit,"lap":key,"driver_number":int(key.rsplit("_",1)[1]),"s_m":float(cs[i]),"duration_s":float(ct[j]-ct[i-1]),"rise_pct":rise,"slope_pct_s":rise/dt,"reversals":reversals,"throttle_sd":float(np.std(vals)),"gear_changes":int(np.sum(np.diff(gear[i-1:j+1])!=0)),"speed_entry_kmh":float(speed[i]),"drs":int(np.max(drs[i-1:j+1])),"brake_overlap_pct":float(np.mean(brake[i-1:j+1]>0)*100),"gps_error_m":float(np.interp(ct[i],gt,err))})
                i=j+1
            else: i+=1
        lap_rows.append({"lap":key,"gps_n":len(gps),"car_n":len(car),"centerline_m":round(length,1),"projected_m":round(float(sd[-1]),1),"coverage_pct":round(float(sd[-1]/length*100),2),"alignment_fit_score_m":round(float(fit_score),3),"projection_rmse_m":round(float(np.sqrt(np.mean(err**2))),2),"projection_p95_m":round(float(np.quantile(err,.95)),2),"max_gps_gap_s":round(float(gaps.max()),3),"car_samples_valid_pct":round(float(valid.mean()*100),2),"direction":direction})
    # Count distinct peer laps in a circular 100m neighbourhood.
    # This remains an exploratory spatial bin, not a validated corner identity.
    circuit_lengths={c:float(np.median([x["centerline_m"] for x in lap_rows if x["lap"].startswith(c+"_")])) for c in TRACKS}
    for e in events:
        length=circuit_lengths[e["circuit"]]
        peer_laps=set()
        for p in events:
            if p["circuit"]!=e["circuit"] or p["lap"]==e["lap"]:
                continue
            delta=abs(p["s_m"]-e["s_m"])%length
            circular_delta=min(delta,length-delta)
            if circular_delta<=100:
                peer_laps.add(p["lap"])
        e["same_zone_peer_laps"]=len(peer_laps)
    out={"status":"SPATIAL_EVENT_DIAGNOSTIC_NOT_PILOT_VALIDATION","centerline_source":"TUMFTM/racetrack-database commit e59595d1f3573b30d1ded6a08984935b957688e0 (LGPL-3.0; original centerlines from OpenStreetMap)","thresholds":{"throttle_start_pct":20,"throttle_target_pct":95,"duration_s":[.2,3],"gps_gap_max_s":.75,"median_filter_kernel":3,"spatial_peer_radius_m":100},"lap_quality":lap_rows,"events":events,"summary":{}}
    for c in TRACKS:
        es=[e for e in events if e["circuit"]==c]; ls=[x for x in lap_rows if x["lap"].startswith(c+"_")]
        out["summary"][c]={"laps":len(ls),"events":len(es),"median_slope_pct_s":round(float(np.median([e["slope_pct_s"] for e in es])),2) if es else None,"median_reversals":round(float(np.median([e["reversals"] for e in es])),2) if es else None,"median_throttle_sd":round(float(np.median([e["throttle_sd"] for e in es])),2) if es else None,"events_with_2plus_peer_laps":sum(e["same_zone_peer_laps"]>=2 for e in es),"max_projection_rmse_m":max(x["projection_rmse_m"] for x in ls),"min_car_valid_pct":min(x["car_samples_valid_pct"] for x in ls)}
    (ROOT/"acceleration_mastery_spatial_diagnostic.json").write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n")
    with (ROOT/"acceleration_mastery_spatial_events.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(events[0]) if events else []); w.writeheader(); w.writerows(events)
    print(json.dumps(out["summary"],indent=2,ensure_ascii=False))
if __name__=="__main__": main()


