"""V364 — Imola centerline length reference and sampling diagnostic."""
from __future__ import annotations
import math
from typing import Any

def audit_centerline_reference_v364(track: dict[str, Any], reference_length_m: float, *, tolerance_fraction: float = 0.001) -> dict[str, Any]:
    if isinstance(reference_length_m, bool) or not isinstance(reference_length_m, (int,float)) or not math.isfinite(reference_length_m) or reference_length_m <= 0:
        raise ValueError("reference_length_m must be a positive finite number")
    if not math.isfinite(tolerance_fraction) or tolerance_fraction < 0:
        raise ValueError("tolerance_fraction must be finite and non-negative")
    points=track.get("points")
    if not isinstance(points,list) or len(points)<3:
        raise ValueError("at least three points required")
    distances=[]
    for point in points:
        if not isinstance(point,(list,tuple)) or len(point)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in point):
            raise ValueError("invalid or non-finite coordinate")
    for a,b in zip(points,points[1:]):
        d=math.hypot(float(b[0])-float(a[0]),float(b[1])-float(a[1]))
        if d<=1e-6: raise ValueError("zero-length consecutive segment")
        distances.append(d)
    if math.hypot(points[0][0]-points[-1][0],points[0][1]-points[-1][1])>1e-6:
        distances.append(math.hypot(points[0][0]-points[-1][0],points[0][1]-points[-1][1]))
    distances.sort()
    length=sum(distances)
    error=length-reference_length_m
    fraction=error/reference_length_m
    nearest_rank=lambda p: distances[max(0,math.ceil(p*len(distances))-1)]
    return {
        "point_count":len(points),
        "segment_count":len(distances),
        "explicitly_closed":math.hypot(points[0][0]-points[-1][0],points[0][1]-points[-1][1])<=1e-6,
        "polyline_length_m":round(length,2),
        "reference_length_m":round(float(reference_length_m),2),
        "length_error_m":round(error,2),
        "length_error_fraction":round(fraction,6),
        "length_status":"WITHIN_REFERENCE_TOLERANCE" if abs(fraction)<=tolerance_fraction else "REVIEW_REQUIRED",
        "segment_median_m":round(nearest_rank(0.50),2),
        "segment_p95_m":round(nearest_rank(0.95),2),
        "segment_max_m":round(distances[-1],2),
    }
