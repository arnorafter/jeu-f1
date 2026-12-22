from __future__ import annotations
import argparse,csv,gzip,io,json,zipfile,hashlib
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import openpyxl

SCALE=0.1
THRESH=22.222222

def ts(v): return datetime.fromisoformat(v.replace('Z','+00:00')).timestamp()

def read_gz(z,n):
    with gzip.GzipFile(fileobj=io.BytesIO(z.read(n))) as f:
        return list(csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig')))

def kabsch(a,b):
    ac=a.mean(0);bc=b.mean(0);x=a-ac;y=b-bc
    u,_,vt=np.linalg.svd(x.T@y);cor=np.eye(2);cor[-1,-1]=np.linalg.det(u@vt);r=u@cor@vt
    return r,bc-ac@r

def align_and_project(gps,center,seglen):
    tree=cKDTree(center);best=None
    for deg in range(0,360,45):
        a=np.deg2rad(deg);r0=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        tr=(gps-gps.mean(0))@r0+center.mean(0)
        for _ in range(30):
            d,ix=tree.query(tr);keep=d<=np.quantile(d,.85)
            r,t=kabsch(gps[keep],center[ix[keep]]);tr=gps@r+t
        d,ix=tree.query(tr);score=np.sqrt(np.mean(np.sort(d)[:max(5,int(.85*len(d)))]**2))
        if best is None or score<best[0]:best=(score,tr,d)
    _,tr,dist=best
    d,near=tree.query(tr,k=4)
    n=len(center);cum=np.r_[0,np.cumsum(seglen)];svals=[];proj_dist=[]
    for p,cands in zip(tr,near):
        segs=set()
        for ix in cands:
            segs.add(int(ix)%n);segs.add((int(ix)-1)%n)
        bestd=1e30;best_s=0
        for i in segs:
            a=center[i];b=center[(i+1)%n];v=b-a;den=float(v@v)
            q=0 if den==0 else float(np.clip(((p-a)@v)/den,0,1))
            pp=a+q*v;dd=float(np.linalg.norm(p-pp))
            if dd<bestd:bestd=dd;best_s=float(cum[i]+q*seglen[i])
        svals.append(best_s);proj_dist.append(bestd)
    s=np.asarray(svals);length=float(cum[-1]);un=np.unwrap(s*2*np.pi/length)*length/(2*np.pi)
    direction=1 if np.median(np.diff(un))>=0 else -1
    # Keep absolute centreline phase: resetting to zero at the first GPS sample
    # shifts every portion boundary when the lap begins away from centerline point 0.
    if direction>0:un=np.maximum.accumulate(un)
    rmse=float(np.sqrt(np.mean(np.asarray(proj_dist)**2)))
    return tr,un,rmse,length,direction

def corner_zones(points,portions,mode):
    n=len(points);ds=np.array([p['ds'] for p in points]);cum=np.r_[0,np.cumsum(ds)];length=cum[-1]
    out=np.zeros(n,dtype=bool);rel=np.zeros(n,dtype=bool);eligible=[]
    for p in portions:
        rad=float(p['radius_median_m'])
        if mode=='strict':
            if rad<50.0:target='out';zone_length=120.0
            elif 50.0<=rad<100.0:target='rel';zone_length=120.0
            else:continue
        else:
            if rad<80.0:target='out';zone_length=250.0
            elif 80.0<=rad<250.0:target='rel';zone_length=120.0
            else:continue
        eligible.append(((float(p['start_m'])+float(p['length_m']))%length,target,zone_length))
    for i,position in enumerate(cum[:-1]):
        candidates=[]
        for end_s,target,zone_length in eligible:
            distance=(position-end_s)%length
            if 0.0<distance<=zone_length:candidates.append((distance,target))
        if candidates:
            _,target=min(candidates,key=lambda x:x[0])
            if target=='out':out[i]=True
            else:rel[i]=True
    return cum,out,rel

def feature_counts(car_rows,gps_rows,geom):
    pts=geom['points'];center=np.array([[p['x'],p['y']] for p in pts]);seglen=np.array([p['ds'] for p in pts]);n=len(pts);length=float(seglen.sum())
    gps_t=np.array([ts(r['date']) for r in gps_rows]);gps_xy=np.array([[float(r['x'])*SCALE,float(r['y'])*SCALE] for r in gps_rows])
    gps_order=np.argsort(gps_t);gps_t=gps_t[gps_order];gps_xy=gps_xy[gps_order]
    _,gps_s,rmse,_,direction=align_and_project(gps_xy,center,seglen)
    if direction<0:raise ValueError('Reverse-direction lap: centerline orientation must be normalized before event allocation')
    t=np.array([ts(r['date']) for r in car_rows]);speed=np.array([float(r['speed'])/3.6 for r in car_rows]);thr=np.array([float(r['throttle']) for r in car_rows]);brake=np.array([float(r['brake']) for r in car_rows])
    order=np.argsort(t);t=t[order];speed=speed[order];thr=thr[order];brake=brake[order]
    s=np.interp(t,gps_t,gps_s)
    cum,out_strict,rel_strict=corner_zones(pts,geom['portions'],'strict')
    _,out_broad,rel_broad=corner_zones(pts,geom['portions'],'broad')
    typ=[p['type'] for p in pts]
    smooth_acc=np.full(len(t)-1,np.nan);brake_share=np.zeros(len(t)-1);throttle_mean=np.zeros(len(t)-1);throttle_delta=np.zeros(len(t)-1);valid=np.zeros(len(t)-1,dtype=bool)
    for i in range(len(t)-1):
        dt=t[i+1]-t[i]
        if dt<=0 or dt>.75:continue
        mid=(t[i]+t[i+1])/2
        left=max(0,int(np.argmin(np.abs(t-(mid-.5)))))
        right=min(len(t)-1,int(np.argmin(np.abs(t-(mid+.5)))))
        ix=np.arange(left,right+1)
        if len(ix)<3:continue
        tw=t[ix];gaps=np.diff(tw);span=tw[-1]-tw[0]
        if not(.75<=span<=1.25) or (len(gaps) and gaps.max()>.75):continue
        acc=float(np.polyfit(tw-tw.mean(),speed[ix],1)[0])
        smooth_acc[i]=acc;brake_share[i]=float(np.mean(brake[ix]>0));throttle_mean[i]=float(np.mean(thr[ix]));throttle_delta[i]=float(thr[ix[-1]]-thr[ix[0]])
        valid[i]=True
    result={k:0.0 for k in ['strong_braking','medium_braking','fast_corner','slow_corner','out_strict','relaunch_strict','out_broad','relaunch_broad']}
    eligible_distance=0.0
    for i in range(len(t)-1):
        if not valid[i]:continue
        dt=t[i+1]-t[i];vmean=(speed[i]+speed[i+1])/2;distance=vmean*dt
        if distance<=0:continue
        s0=float(s[i]);s1=float(s[i+1]);ds=s1-s0
        if ds<0:ds+=length
        if ds<=0 or ds>length/4:continue
        eligible_distance+=distance
        pieces=[];position=s0%length;remaining=ds;travelled=0.0
        while remaining>1e-6 and len(pieces)<100:
            seg=int(np.searchsorted(cum,position,side='right')-1);seg=max(0,min(seg,n-1))
            edge=cum[seg+1] if seg+1<len(cum) else length
            available=edge-position
            if available<=1e-8:position=0;continue
            take=min(remaining,available);pieces.append((seg,take));remaining-=take;travelled+=take;position=(position+take)%length
        if not pieces or travelled<=0:continue
        acc=float(smooth_acc[i]);brake_active=brake_share[i]>=.5;decel=-acc
        for seg,part in pieces:
            weight=distance*(part/travelled);shared=None
            if brake_active and decel>0:
                shared='strong_braking' if decel>=THRESH else 'medium_braking'
            else:
                category=typ[seg]
                if category=='Virage rapide':shared='fast_corner'
                elif category=='Virage lent':shared='slow_corner'
            if shared:
                result[shared]+=weight
            else:
                if acc>0 and out_strict[seg] and throttle_delta[i]>=10:result['out_strict']+=weight
                elif acc>0 and rel_strict[seg] and throttle_mean[i]>=95:result['relaunch_strict']+=weight
                if acc>0 and out_broad[seg] and throttle_mean[i]>=60:result['out_broad']+=weight
                elif acc>0 and rel_broad[seg] and throttle_mean[i]>=95:result['relaunch_broad']+=weight
    strict_assigned=sum(result[k] for k in ['strong_braking','medium_braking','fast_corner','slow_corner','out_strict','relaunch_strict'])
    broad_assigned=sum(result[k] for k in ['strong_braking','medium_braking','fast_corner','slow_corner','out_broad','relaunch_broad'])
    result.update({'eligible_distance_m':eligible_distance,'assigned_distance_m':strict_assigned,'assigned_broad_distance_m':broad_assigned,'assigned_share_pct':100*strict_assigned/eligible_distance if eligible_distance else 0,'assigned_broad_share_pct':100*broad_assigned/eligible_distance if eligible_distance else 0,'alignment_rmse_m':rmse,'direction_sign':direction})
    result['family1_strict_m']=result['strong_braking']+result['medium_braking']+result['out_strict']
    result['family2_strict_m']=result['fast_corner']+result['slow_corner']+result['relaunch_strict']
    result['family1_broad_m']=result['strong_braking']+result['medium_braking']+result['out_broad']
    result['family2_broad_m']=result['fast_corner']+result['slow_corner']+result['relaunch_broad']
    return result

def load_geometry_workbook(path):
    wb=openpyxl.load_workbook(path,data_only=True,read_only=True)
    summary=wb['Synthèse 18 circuits'];header=next(summary.iter_rows(values_only=True));ix={v:i for i,v in enumerate(header)}
    meta={}
    for row in summary.iter_rows(min_row=2,values_only=True):
        name=row[ix['Circuit']]
        meta[name]={'reference_length_m':float(row[ix['Longueur de référence GeoJSON m']]),'geometry_source':row[ix['Source géométrie']],'length_error_pct':float(row[ix['Écart %']])}
    mapping={'australia':'Australia','austria':'Autriche','barcelona':'Espagne','brazil':'Brazil','canada':'Canada','china':'Chine','japan':'Japon','mexico':'Mexico','austin':'États-Unis'}
    geometry={slug:{'circuit_name':name,'metadata':meta[name],'points':[],'portions':[]} for slug,name in mapping.items()}
    sheet=wb['Points géométriques'];header=next(sheet.iter_rows(values_only=True));ix={v:i for i,v in enumerate(header)}
    for row in sheet.iter_rows(min_row=2,values_only=True):
        name=row[ix['Circuit']]
        for slug,circuit_name in mapping.items():
            if name==circuit_name:
                geometry[slug]['points'].append({'i':int(row[ix['Point']]),'x':float(row[ix['X local m']]),'y':float(row[ix['Y local m']]),'ds':float(row[ix['Distance segment suivant m']]),'radius':float(row[ix['Rayon courbure estimé m']]),'type':row[ix['Type portion']],'traction_zone':bool(row[ix['Zone traction estimée']])})
    sheet=wb['Portions successives'];header=next(sheet.iter_rows(values_only=True));ix={v:i for i,v in enumerate(header)}
    for row in sheet.iter_rows(min_row=2,values_only=True):
        name=row[ix['Circuit']]
        for slug,circuit_name in mapping.items():
            if name==circuit_name:
                geometry[slug]['portions'].append({'portion':int(row[ix['Portion']]),'type':row[ix['Type']],'start_m':float(row[ix['Début m']]),'length_m':float(row[ix['Longueur m']]),'radius_median_m':float(row[ix['Rayon médian m']])})
    wb.close()
    for g in geometry.values():
        g['points'].sort(key=lambda x:x['i']);g['portions'].sort(key=lambda x:x['portion'])
    return geometry

def audit(zip_path,geometry_path):
    z=zipfile.ZipFile(zip_path);geometry=load_geometry_workbook(geometry_path);out=[]
    for slug,geom in geometry.items():
        files=[name for name in z.namelist() if name.startswith(slug+'/driver_') and name.endswith('/location.csv.gz')]
        if len(files)!=6:raise ValueError(f'{slug}: expected 6 laps, got {len(files)}')
        lap_results=[]
        for location_name in files:
            lapdir=location_name.rsplit('/',1)[0];car_name=lapdir+'/car_data.csv.gz'
            lap_results.append(feature_counts(read_gz(z,car_name),read_gz(z,location_name),geom))
        sums={key:sum(row[key] for row in lap_results) for key in ['strong_braking','medium_braking','fast_corner','slow_corner','out_strict','relaunch_strict','out_broad','relaunch_broad','eligible_distance_m','assigned_distance_m','assigned_broad_distance_m']}
        f1s=sums['strong_braking']+sums['medium_braking']+sums['out_strict'];f2s=sums['fast_corner']+sums['slow_corner']+sums['relaunch_strict']
        f1b=sums['strong_braking']+sums['medium_braking']+sums['out_broad'];f2b=sums['fast_corner']+sums['slow_corner']+sums['relaunch_broad']
        out.append({'circuit':slug,'laps':6,'geometry_source':geom['metadata']['geometry_source'],'geometry_length_error_pct':geom['metadata']['length_error_pct'],'max_alignment_rmse_m':round(max(row['alignment_rmse_m'] for row in lap_results),3),'strict':{key:round(sums[key],1) for key in ['strong_braking','medium_braking','fast_corner','slow_corner','out_strict','relaunch_strict']},'broad':{key:round(sums[key],1) for key in ['strong_braking','medium_braking','fast_corner','slow_corner','out_broad','relaunch_broad']},'family_balance':{'strict_family1_m':round(f1s,1),'strict_family2_m':round(f2s,1),'strict_family1_share_pct':round(100*f1s/(f1s+f2s),2),'broad_family1_m':round(f1b,1),'broad_family2_m':round(f2b,1),'broad_family1_share_pct':round(100*f1b/(f1b+f2b),2)},'coverage':{'eligible_distance_m':round(sums['eligible_distance_m'],1),'strict_assigned_distance_m':round(sums['assigned_distance_m'],1),'strict_assigned_share_pct':round(100*sums['assigned_distance_m']/sums['eligible_distance_m'],2),'broad_assigned_distance_m':round(sums['assigned_broad_distance_m'],1),'broad_assigned_share_pct':round(100*sums['assigned_broad_distance_m']/sums['eligible_distance_m'],2)},'lap_details':lap_results})
    strict1=sum(row['family_balance']['strict_family1_m'] for row in out);strict2=sum(row['family_balance']['strict_family2_m'] for row in out)
    broad1=sum(row['family_balance']['broad_family1_m'] for row in out);broad2=sum(row['family_balance']['broad_family2_m'] for row in out)
    return {'version':'V183','source_run_id':51145620029,'source_artifact':'v180-openf1-qualifying-raw','geometry_workbook':Path(geometry_path).name,'geometry_sha256':hashlib.sha256(Path(geometry_path).read_bytes()).hexdigest(),'threshold_mps2':THRESH,'scope':{'circuits':len(out),'laps':sum(row['laps'] for row in out),'circuits_new_vs_v178':['australia','barcelona','brazil','china','mexico','austin'],'overlap_with_v178':['austria','canada','japan']},'definition_comparison':{'strict_v177':'positive acceleration + throttle increase >=10 points within 120m after a corner portion with median radius <50m; relaunch positive acceleration + throttle >=95 within 120m after a corner portion with median radius 50–100m','broad_v178':'positive acceleration + throttle >=60 within 250m after a corner portion with median radius <80m; relaunch positive acceleration + throttle >=95 within 120m after a corner portion with median radius 80–250m','allocation':'Each valid car_data interval is allocated once; split by centreline portion distance and weighted by measured-speed distance. Braking has priority over corners, then acceleration. Strict and broad acceleration definitions are evaluated independently.'},'global_family_balance':{'strict_family1_m':round(strict1,1),'strict_family2_m':round(strict2,1),'strict_family1_share_pct':round(100*strict1/(strict1+strict2),2),'broad_family1_m':round(broad1,1),'broad_family2_m':round(broad2,1),'broad_family1_share_pct':round(100*broad1/(broad1+broad2),2)},'circuits':out,'governance':{'game_driver_scores_inferred':False,'game_coefficients_modified':False,'game_rules_modified':False,'qualifications_characteristic_started':False,'2024_drivers_are_instrumentation_only':True},'limitations':['V183 covers the nine circuits accepted by V182; six are new relative to V178 and three overlap for cross-check.','V183 event volumes are an exploratory comparison of V177 and V178 acceleration-zone definitions; neither is selected as final game rule.','Raw telemetry is 2024 qualifying data and uses 2024 drivers only as measurement instruments.','No game pilot score, lap-time gain/loss, coefficient or normalization is calculated.','The V4 coefficient source audit remains separate; four game-pilot input score columns still require a traceable source.']}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--zip',required=True)
    parser.add_argument('--geometry-workbook',required=True)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    result=audit(args.zip,args.geometry_workbook)
    Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({'circuits':result['scope']['circuits'],'laps':result['scope']['laps'],'results':[{key:value for key,value in row.items() if key!='lap_details'} for row in result['circuits']]},ensure_ascii=False,indent=2))
