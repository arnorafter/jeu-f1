"""V174: extract six exclusive circuit-demand exposures from raw F1 telemetry."""
from __future__ import annotations
import argparse, gzip, io, json, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

REFERENCE_LENGTH = {"Abu Dhabi":5281,"Austin":5514,"Austria":4318,"Barcelona":4655,"Canada":4361,"Imola":4909,"Japan":5807,"Monza":5793,"Bahrain":5412,"Silverstone":5891,"Spa":7004}
DONNEES_CIRCUITS = {"Abu Dhabi":"abu_dhabi","Austin":"austin","Austria":"austria","Barcelona":"barcelona","Canada":"canada","Imola":"imola","Japan":"japan","Monza":"monza"}
FOUR_GP_SHEETS = {"Bahrain":(3,4,2),"Silverstone":(17,18,16),"Spa":(24,25,23)}
FEATURE_KEYS = ("strong_braking","medium_braking","fast_corner","slow_corner","accel_after_slow_corner","accel_after_fast_corner")

def _parse_dt(frame, column):
    out=frame.copy()
    out["ts"]=pd.to_datetime(out[column],utc=True,format="mixed",errors="coerce")
    return out

def read_gz_csv_from_zip(archive, member):
    return pd.read_csv(io.BytesIO(gzip.decompress(archive.read(member))))

def _column_index(cell_ref):
    letters="".join(ch for ch in cell_ref if ch.isalpha())
    value=0
    for ch in letters.upper(): value=value*26+ord(ch)-64
    return value-1

def read_xlsx_sheet_streaming(path, sheet_number):
    rows=[]; headers=None
    member=f"xl/worksheets/sheet{sheet_number}.xml"
    with zipfile.ZipFile(path) as workbook, workbook.open(member) as stream:
        for _,element in ET.iterparse(stream,events=("end",)):
            if not (element.tag.endswith("}row") or element.tag=="row"): continue
            row={}
            for cell in element:
                if not (cell.tag.endswith("}c") or cell.tag=="c"): continue
                index=_column_index(cell.attrib.get("r","A1")); value=None
                for child in cell:
                    if child.tag.endswith("}v") or child.tag=="v": value=child.text
                    elif child.tag.endswith("}is") or child.tag=="is":
                        for node in child.iter():
                            if node.tag.endswith("}t") or node.tag=="t": value=node.text
                row[index]=value
            if headers is None: headers=[row.get(i) for i in range(max(row)+1)]
            else: rows.append([row.get(i) for i in range(len(headers))])
            element.clear()
    return pd.DataFrame(rows,columns=headers or [])

def _gps_curvature(gps):
    gps=_parse_dt(gps,"date")
    gps["driver_number"]=pd.to_numeric(gps["driver_number"],errors="coerce")
    gps=gps.dropna(subset=["ts","driver_number","x","y"]).copy()
    gps=gps[(gps.x!=0)|(gps.y!=0)].copy()
    gps["xm"]=pd.to_numeric(gps["x"],errors="coerce")/10.0
    gps["ym"]=pd.to_numeric(gps["y"],errors="coerce")/10.0
    parts=[]
    for _,group in gps.groupby("driver_number",sort=False):
        group=group.sort_values("ts").copy()
        x=group.xm.to_numpy(dtype=float); y=group.ym.to_numpy(dtype=float)
        xs=pd.Series(x).rolling(7,center=True,min_periods=1).mean().to_numpy()
        ys=pd.Series(y).rolling(7,center=True,min_periods=1).mean().to_numpy()
        dx=np.gradient(xs); dy=np.gradient(ys)
        heading=np.unwrap(np.arctan2(dy,dx))
        ds=np.hypot(np.diff(xs,prepend=xs[0]),np.diff(ys,prepend=ys[0]))
        curvature=np.abs(np.gradient(heading)/np.maximum(ds,0.5))
        group["curvature"]=pd.Series(curvature).rolling(5,center=True,min_periods=1).median().to_numpy()
        parts.append(group[["driver_number","ts","curvature"]])
    if not parts: return pd.DataFrame(columns=["driver_number","ts","curvature"])
    return pd.concat(parts,ignore_index=True).sort_values("ts")

def fill_short_gaps(mask,dt_s,max_gap_s=0.45):
    result=np.asarray(mask,dtype=bool).copy(); index=0
    while index<len(result):
        if result[index]: index+=1; continue
        end=index
        while end<len(result) and not result[end]: end+=1
        if index>0 and end<len(result) and float(np.sum(dt_s[index:end]))<=max_gap_s: result[index:end]=True
        index=end
    return result

def count_events(mask,dt_s,min_duration_s=0.25):
    active=np.asarray(mask,dtype=bool)
    starts=np.flatnonzero(active & ~np.r_[False,active[:-1]])
    ends=np.flatnonzero(active & ~np.r_[active[1:],False])+1
    return sum(float(np.sum(dt_s[a:b]))>=min_duration_s for a,b in zip(starts,ends))

def classify_feature_masks(speed_kmh,throttle_pct,brake_active,rpm,curvature_1pm,acceleration_mps2,dt_s,time_s):
    speed=np.asarray(speed_kmh,dtype=float); throttle=np.asarray(throttle_pct,dtype=float)
    brake=np.asarray(brake_active,dtype=bool); rpm=np.asarray(rpm,dtype=float)
    curvature=np.asarray(curvature_1pm,dtype=float); acceleration=np.asarray(acceleration_mps2,dtype=float)
    dt=np.asarray(dt_s,dtype=float); times=np.asarray(time_s,dtype=float)
    valid=(speed>30)&(speed<=380)&(rpm>0)&(dt>=0.15)&(dt<=0.40)
    strong=valid&brake&(acceleration<=-15.0)
    medium=valid&brake&(acceleration>-15.0)&(acceleration<=-4.0)
    corner=valid&(curvature>=0.0015)
    fast=corner&(speed>=160)&~(strong|medium)
    slow=corner&(speed<160)&~(strong|medium)
    last_class=np.zeros(len(speed),dtype=np.int8); previous_class=0; previous_corner_time=-1e9
    for i,current_time in enumerate(times):
        if slow[i]: previous_class=1; previous_corner_time=current_time
        elif fast[i]: previous_class=2; previous_corner_time=current_time
        if current_time-previous_corner_time>2.5: previous_class=0
        last_class[i]=previous_class
    acceleration_phase=valid&(throttle>=95.0)&(acceleration>=1.0)&~(strong|medium|fast|slow)
    ap=acceleration_phase&(last_class==1); am=acceleration_phase&(last_class==2)
    raw={"strong_braking":strong,"medium_braking":medium,"fast_corner":fast,"slow_corner":slow,"accel_after_slow_corner":ap,"accel_after_fast_corner":am}
    closed={}; occupied=np.zeros(len(speed),dtype=bool)
    for key in FEATURE_KEYS:
        candidate=fill_short_gaps(raw[key],dt,0.45)&valid&~occupied
        closed[key]=candidate; occupied|=candidate
    if np.any(np.sum(np.vstack([closed[k] for k in FEATURE_KEYS]),axis=0)>1):
        raise AssertionError("Feature masks overlap after exclusivity enforcement")
    return valid,np.maximum(0.0,speed/3.6*dt),closed

def process_circuit(name,car,gps,laps,source,weather=None,weather_note="weather_unavailable"):
    car=_parse_dt(car,"date")
    for col in ("driver_number","speed","throttle","brake","rpm"): car[col]=pd.to_numeric(car[col],errors="coerce")
    car=car.dropna(subset=["ts","driver_number","speed","throttle","brake","rpm"]).sort_values(["driver_number","ts"])
    gps=_parse_dt(gps,"date"); gps["driver_number"]=pd.to_numeric(gps["driver_number"],errors="coerce")
    gps=gps.dropna(subset=["ts","driver_number","x","y"]).sort_values(["driver_number","ts"])
    laps=_parse_dt(laps,"date_start"); laps["driver_number"]=pd.to_numeric(laps["driver_number"],errors="coerce")
    if "is_pit_out_lap" in laps: laps["is_pit_out_lap"]=pd.to_numeric(laps["is_pit_out_lap"],errors="coerce").fillna(1).astype(int).eq(1)
    for col in ("duration_sector_1","duration_sector_2","duration_sector_3","lap_duration"): laps[col]=pd.to_numeric(laps[col],errors="coerce")
    valid_laps=laps.dropna(subset=["ts","driver_number","lap_duration","duration_sector_1","duration_sector_2","duration_sector_3"]).copy()
    if "is_pit_out_lap" in valid_laps: valid_laps=valid_laps[~valid_laps.is_pit_out_lap]
    valid_laps=valid_laps[(valid_laps.lap_duration>=55)&(valid_laps.lap_duration<=160)]
    wet_excluded=0; weather_verified=weather is not None
    if weather is not None:
        weather=_parse_dt(weather,"date")
        weather["rainfall"]=pd.to_numeric(weather["rainfall"],errors="coerce").fillna(1).astype(int)
        weather=weather.dropna(subset=["ts"]).sort_values("ts").reset_index(drop=True)
        weather_ns=weather.ts.astype("int64").to_numpy(); dry_indices=[]
        for index,lap in valid_laps.iterrows():
            midpoint=lap.ts+pd.Timedelta(seconds=float(lap.lap_duration)/2)
            pos=int(np.searchsorted(weather_ns,midpoint.value))
            candidates=[p for p in (pos-1,pos) if 0<=p<len(weather)]
            if not candidates: continue
            nearest=min(candidates,key=lambda p:abs((weather.iloc[p].ts-midpoint).total_seconds()))
            if abs((weather.iloc[nearest].ts-midpoint).total_seconds())>90: continue
            if int(weather.iloc[nearest].rainfall)>0: wet_excluded+=1; continue
            dry_indices.append(index)
        valid_laps=valid_laps.loc[dry_indices]
    valid_laps=valid_laps.sort_values("lap_duration").groupby("driver_number",group_keys=False).head(2)
    lap_rows=[]
    for _,lap in valid_laps.iterrows():
        start=lap.ts; end=start+pd.Timedelta(seconds=float(lap.lap_duration)); driver=lap.driver_number
        car_lap=car[(car.driver_number==driver)&(car.ts>=start)&(car.ts<=end)].copy().sort_values("ts")
        gps_lap=gps[(gps.driver_number==driver)&(gps.ts>=start)&(gps.ts<=end)].copy().sort_values("ts")
        if len(car_lap)<100 or len(gps_lap)<80: continue
        curvature=_gps_curvature(gps_lap)
        data=pd.merge_asof(car_lap.sort_values("ts"),curvature.sort_values("ts"),on="ts",direction="nearest",tolerance=pd.Timedelta("350ms"))
        data=data.dropna(subset=["curvature","speed","throttle","brake","rpm"]).sort_values("ts")
        if len(data)<100: continue
        time_s=data.ts.astype("int64").to_numpy()/1e9; dt=np.diff(time_s,prepend=time_s[0])
        speed=data.speed.to_numpy(dtype=float)
        smooth_speed=pd.Series(speed/3.6).rolling(5,center=True,min_periods=1).median().to_numpy()
        acceleration=np.gradient(smooth_speed,time_s)
        valid,distance,masks=classify_feature_masks(speed,data.throttle.to_numpy(dtype=float),data.brake.to_numpy(dtype=float)>0,data.rpm.to_numpy(dtype=float),data.curvature.to_numpy(dtype=float),acceleration,dt,time_s)
        valid_distance=float(distance[valid].sum())
        if valid_distance<0.65*REFERENCE_LENGTH[name]: continue
        row={"driver_number":int(driver),"lap_number":int(lap.lap_number),"lap_duration_s":float(lap.lap_duration),"valid_distance_m":valid_distance,"coverage_vs_reference":valid_distance/REFERENCE_LENGTH[name],"sample_count":int(valid.sum())}
        for key in FEATURE_KEYS:
            row[key+"_m"]=float(distance[masks[key]].sum()); row[key+"_events"]=count_events(masks[key],dt)
        row["unclassified_valid_m"]=valid_distance-sum(row[key+"_m"] for key in FEATURE_KEYS)
        lap_rows.append(row)
    if not lap_rows: return {"circuit":name,"source":source,"status":"no_valid_laps","laps":0,"drivers":0}
    frame=pd.DataFrame(lap_rows); per_driver=frame.groupby("driver_number").mean(numeric_only=True)
    summary={"circuit":name,"source":source,"status":"diagnostic_extraction","laps":len(frame),"drivers":len(per_driver),"weather_status":"verified_dry" if weather_verified else weather_note,"wet_laps_excluded":wet_excluded,"reference_length_m":REFERENCE_LENGTH[name],"median_valid_distance_m":float(per_driver.valid_distance_m.median()),"median_coverage_vs_reference":float(per_driver.coverage_vs_reference.median()),"sample_count_median_per_lap":float(per_driver.sample_count.median())}
    for key in FEATURE_KEYS:
        summary[key+"_m_per_lap"]=float(per_driver[key+"_m"].median())
        summary[key+"_events_per_lap"]=float(per_driver[key+"_events"].median())
    summary["slow_corner_exit_opportunities_per_lap"]=summary["slow_corner_events_per_lap"]
    summary["unclassified_valid_m_per_lap"]=float(per_driver.unclassified_valid_m.median())
    summary["double_count_check"]="PASS"
    return summary

def run_full_audit(donnees_zip,four_gp_xlsx):
    results=[]
    with zipfile.ZipFile(donnees_zip) as archive:
        for circuit,folder in DONNEES_CIRCUITS.items():
            base=f"DONNEES_F1_COMPLETES/2024/{folder}/qualifying/"
            try:
                car=read_gz_csv_from_zip(archive,base+"car_data.csv.gz")
                gps=read_gz_csv_from_zip(archive,base+"location.csv.gz")
                laps=read_gz_csv_from_zip(archive,base+"laps.csv.gz")
                session=json.loads(archive.read(base+"session.json"))
                actual=session["meeting"]["circuit_short_name"]
                if circuit=="Austin" and actual.lower()!="austin":
                    results.append({"circuit":circuit,"status":"source_mismatch","actual":actual}); continue
                weather_path=base+"weather.csv.gz"
                weather=read_gz_csv_from_zip(archive,weather_path) if weather_path in archive.namelist() else None
                results.append(process_circuit(circuit,car,gps,laps,"DONNEES_F1_COMPLETES_RESULTATS.zip / v9",weather))
            except Exception as error:
                results.append({"circuit":circuit,"status":"source_error","error":str(error)})
        for circuit,(car_sheet,gps_sheet,laps_sheet) in FOUR_GP_SHEETS.items():
            try:
                car=read_xlsx_sheet_streaming(four_gp_xlsx,car_sheet)
                gps=read_xlsx_sheet_streaming(four_gp_xlsx,gps_sheet)
                laps=read_xlsx_sheet_streaming(four_gp_xlsx,laps_sheet)
                weather=None; weather_note="weather_unavailable"; folder=circuit.lower()
                weather_path=f"DONNEES_F1_COMPLETES/2024/{folder}/qualifying/weather.csv.gz"
                if weather_path in archive.namelist(): weather=read_gz_csv_from_zip(archive,weather_path)
                if circuit=="Spa": weather_note="mixed_weather_not_filterable"
                results.append(process_circuit(circuit,car,gps,laps,"OpenF1_4_GP_2024_telemetrie.xlsx",weather,weather_note))
            except Exception as error:
                results.append({"circuit":circuit,"status":"source_error","error":str(error)})
    raw_pairs=[r["circuit"] for r in results if r.get("status")=="diagnostic_extraction"]
    return {"version":"V174","raw_pair_circuit_count":len(raw_pairs),"raw_pair_circuits":raw_pairs,"results":results,"pilot_scores_loaded":False,"game_roster_changed":False,"coefficients_calculated":False,"pilot_seconds_calculated":False}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--donnees-zip",required=True)
    parser.add_argument("--four-gp-xlsx",required=True)
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    result=run_full_audit(args.donnees_zip,args.four_gp_xlsx)
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"raw_pair_circuit_count":result["raw_pair_circuit_count"],"output":args.output},ensure_ascii=False))

__all__=["FEATURE_KEYS","fill_short_gaps","count_events","classify_feature_masks","read_xlsx_sheet_streaming","process_circuit","run_full_audit"]
if __name__=="__main__": main()
