"""V138 — project GPS samples onto the aligned circuit portions.

Offline calibration utility only. It does not change production lap times or rules.
"""
from __future__ import annotations
import math
from typing import Any, Sequence
from V137.f1_gps_portion_alignment_v137 import build_point_to_portion_map_v137

def transform_gps_points_v138(gps_points: Sequence[tuple[float, float]], alignment: dict[str, Any]) -> list[tuple[float, float]]:
    required = ("scale", "rotation_rad", "translation_x_m", "translation_y_m", "mirrored")
    if any(key not in alignment for key in required):
        raise ValueError("Alignment result is missing transform parameters")
    scale = float(alignment["scale"])
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("Alignment scale must be finite and positive")
    theta, tx, ty = (float(alignment[k]) for k in ("rotation_rad", "translation_x_m", "translation_y_m"))
    if not all(math.isfinite(v) for v in (theta, tx, ty)):
        raise ValueError("Alignment transform must contain finite values")
    cosine, sine = math.cos(theta), math.sin(theta)
    result = []
    for x, y in gps_points:
        x, y = float(x), float(y)
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("GPS coordinates must be finite")
        if alignment["mirrored"]:
            y = -y
        result.append((scale * (cosine*x - sine*y) + tx, scale * (sine*x + cosine*y) + ty))
    return result

def _project(point, start, end):
    dx, dy = end[0]-start[0], end[1]-start[1]
    length_sq = dx*dx + dy*dy
    fraction = 0.0 if length_sq == 0 else ((point[0]-start[0])*dx + (point[1]-start[1])*dy)/length_sq
    fraction = min(1.0, max(0.0, fraction))
    projected = (start[0]+fraction*dx, start[1]+fraction*dy)
    return fraction, projected, math.hypot(point[0]-projected[0], point[1]-projected[1])

def project_gps_samples_to_portions_v138(*, track_points: Sequence[tuple[float,float]], gps_points: Sequence[tuple[float,float]], alignment: dict[str,Any], portions: Sequence[dict[str,Any]]) -> dict[str,Any]:
    if len(track_points) < 3 or len(gps_points) < 2:
        raise ValueError("At least three track points and two GPS samples are required")
    point_map = build_point_to_portion_map_v137(len(track_points), portions)
    transformed = transform_gps_points_v138(gps_points, alignment)
    projections = []
    for sample_index, point in enumerate(transformed):
        best = None
        for segment_index, start in enumerate(track_points):
            end = track_points[(segment_index+1) % len(track_points)]
            fraction, projected, error = _project(point, start, end)
            candidate = (error, segment_index, fraction, projected)
            if best is None or candidate[0] < best[0]:
                best = candidate
        error, segment_index, fraction, projected = best
        projections.append({"sample_index":sample_index,"segment_index":segment_index,"segment_fraction":fraction,"portion_index":point_map[segment_index],"distance_to_track_m":error,"projected_x_m":projected[0],"projected_y_m":projected[1]})
    errors = [p["distance_to_track_m"] for p in projections]
    return {"projections":projections,"sample_count":len(projections),"mean_error_m":sum(errors)/len(errors),"max_error_m":max(errors),"portion_indices":[p["portion_index"] for p in projections],"track_direction":alignment.get("direction","forward"),"scope":"offline_calibration_research_only","production_chronos_modified":False}

__all__ = ["transform_gps_points_v138","project_gps_samples_to_portions_v138"]
