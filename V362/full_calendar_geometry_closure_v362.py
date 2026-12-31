"""V362 — close the 18-GP centerline source coverage with explicit provenance."""
from __future__ import annotations
import math
from typing import Any, Sequence
from track_centerline_calendar_coverage_v360 import SOURCE_TO_OFFICIAL_GP_V360
OFFICIAL_GPS_V362=("Abu Dhabi","Mexico","Canada","Brazil","Australia","Silverstone","Monza","Imola","Espagne","Autriche","Hockenheim","Nürburgring","Zandvoort","Japon","Belgique","Bahreïn","États-Unis","Chine")

def _validate_track(track: dict[str,Any], label: str) -> dict[str,Any]:
    pts=track.get("points")
    if not isinstance(pts,list) or len(pts)<3 or track.get("point_count")!=len(pts): raise ValueError(f"{label}: invalid point count")
    coords=[]
    for p in pts:
        if not isinstance(p,(list,tuple)) or len(p)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in p): raise ValueError(f"{label}: invalid coordinate")
        coords.append((float(p[0]),float(p[1])))
    segments=[math.hypot(coords[i+1][0]-coords[i][0],coords[i+1][1]-coords[i][1]) for i in range(len(coords)-1)]
    closed=math.hypot(coords[-1][0]-coords[0][0],coords[-1][1]-coords[0][1])<=1e-6
    if not closed: segments.append(math.hypot(coords[0][0]-coords[-1][0],coords[0][1]-coords[-1][1]))
    if any(v<=1e-6 for v in segments): raise ValueError(f"{label}: zero-length segment")
    return {"point_count":len(pts),"diagnostic_polyline_length_m":round(sum(segments),2),"explicitly_closed":closed}

def audit_full_calendar_geometry_v362(v141:dict[str,Any],v361:dict[str,Any],official_gps:Sequence[str]=OFFICIAL_GPS_V362)->dict[str,Any]:
    calendar=tuple(official_gps)
    if len(calendar)!=18 or len(set(calendar))!=18: raise ValueError("V362 requires the exact 18 unique official GP names")
    old=v141.get("tracks"); new=v361.get("tracks")
    if not isinstance(old,list) or v141.get("track_count")!=len(old) or len(old)!=12: raise ValueError("V362 expected the unchanged 12-track V141 dataset")
    if not isinstance(new,list) or len(new)!=6: raise ValueError("V362 expected exactly six additive V361 tracks")
    mapped={}
    for t in old:
        name=t.get("circuit")
        if not isinstance(name,str) or name not in SOURCE_TO_OFFICIAL_GP_V360: raise ValueError(f"V362 unmapped V141 source name: {name}")
        gp=SOURCE_TO_OFFICIAL_GP_V360[name]
        if gp in mapped: raise ValueError(f"V362 duplicate GP mapping: {gp}")
        diag=_validate_track(t,f"V141/{name}")
        mapped[gp]={"source_version":"V141","source_circuit":name,**diag,"widths_available":None}
    for t in new:
        gp=t.get("official_gp")
        if gp not in calendar or gp in mapped: raise ValueError(f"V362 unexpected or duplicate V361 GP: {gp}")
        if not t.get("source_url") or not t.get("source_commit"): raise ValueError(f"V362 missing source provenance: {gp}")
        diag=_validate_track(t,f"V361/{gp}")
        widths=t.get("track_widths_m")
        if t.get("widths_available"):
            if not isinstance(widths,list) or len(widths)!=len(t["points"]): raise ValueError(f"V362 width count mismatch: {gp}")
            for w in widths:
                if not isinstance(w,dict) or any(not isinstance(w.get(k),(int,float)) or w[k]<=0 or not math.isfinite(w[k]) for k in ("left","right")): raise ValueError(f"V362 invalid widths: {gp}")
        elif widths is not None: raise ValueError(f"V362 unavailable widths must remain null: {gp}")
        mapped[gp]={"source_version":"V361","source_circuit":t.get("circuit"),**diag,"widths_available":bool(t.get("widths_available")),"source_commit":t["source_commit"]}
    missing=[gp for gp in calendar if gp not in mapped]
    extra=sorted(set(mapped)-set(calendar))
    if missing or extra or len(mapped)!=18: raise ValueError(f"V362 calendar not closed; missing={missing}, extra={extra}")
    return {"version":"V362","status":"18_OF_18_SOURCE_CENTERLINES_PRESENT","official_gp_count":18,"v141_track_count":12,"v361_track_count":6,"mapped_centerline_count":18,"mapping":[{"official_gp":gp,**mapped[gp]} for gp in calendar],"limitations":["Coverage means a source centerline exists; it is not a topographic accuracy certification.","Polyline lengths are diagnostics only and do not replace V115 calibration.","V141 width fields are not retroactively inferred; Imola source widths remain unavailable.","No vehicle telemetry, lap-time calibration, grip, or Safety Car behavior is inferred."]}
