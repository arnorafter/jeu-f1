"""V361 — audit source-backed geometry additions for the six missing GPs."""
from __future__ import annotations
import math
from typing import Any
EXPECTED = {"Silverstone", "Imola", "Hockenheim", "Nürburgring", "Belgique", "Bahreïn"}
def audit_v361(dataset: dict[str, Any]) -> dict[str, Any]:
    tracks=dataset.get("tracks")
    if not isinstance(tracks,list) or len(tracks)!=6: raise ValueError("V361 must contain exactly six additive circuit records")
    seen=set(); reports=[]
    for t in tracks:
        gp=t.get("official_gp")
        if gp not in EXPECTED or gp in seen: raise ValueError(f"Unexpected or duplicate GP: {gp}")
        seen.add(gp); pts=t.get("points")
        if not isinstance(pts,list) or len(pts)<3 or t.get("point_count")!=len(pts): raise ValueError(f"{gp}: invalid point count")
        if not t.get("source_url") or not t.get("source_commit"): raise ValueError(f"{gp}: source provenance is required")
        for p in pts:
            if not isinstance(p,list) or len(p)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in p): raise ValueError(f"{gp}: invalid coordinate")
        widths=t.get("track_widths_m")
        if t.get("widths_available"):
            if not isinstance(widths,list) or len(widths)!=len(pts): raise ValueError(f"{gp}: width/point mismatch")
            for w in widths:
                if not isinstance(w,dict) or any(not isinstance(w.get(k),(int,float)) or w[k]<=0 for k in ("left","right")): raise ValueError(f"{gp}: invalid track width")
        elif widths is not None: raise ValueError(f"{gp}: widths must be null when unavailable")
        length=sum(math.hypot(pts[(i+1)%len(pts)][0]-p[0],pts[(i+1)%len(pts)][1]-p[1]) for i,p in enumerate(pts))
        reports.append({"official_gp":gp,"point_count":len(pts),"widths_available":bool(t.get("widths_available")),"source_commit":t["source_commit"],"diagnostic_polyline_length_m":round(length,2)})
    missing=sorted(EXPECTED-seen)
    if missing: raise ValueError(f"Missing GP records: {missing}")
    return {"version":"V361","status":"complete_with_source_limitations","track_count":len(reports),"tracks":reports,"limitations":dataset.get("limitations",[])}
