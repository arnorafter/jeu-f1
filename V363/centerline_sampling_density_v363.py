"""V363 — quantify centerline sampling density without altering source geometry."""
from __future__ import annotations
import math
from typing import Any

def audit_sampling_density_v363(tracks: list[dict[str, Any]], *, p95_limit_m: float = 25.0, max_limit_m: float = 50.0) -> list[dict[str, Any]]:
    if p95_limit_m <= 0 or max_limit_m <= 0:
        raise ValueError("thresholds must be positive")
    results = []
    seen = set()
    for track in tracks:
        name = track.get("official_gp")
        points = track.get("points")
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError("missing or duplicate official_gp")
        seen.add(name)
        if not isinstance(points, list) or len(points) < 3:
            raise ValueError(f"{name}: at least three points required")
        distances = []
        for point in points:
            if not isinstance(point, (list, tuple)) or len(point) != 2:
                raise ValueError(f"{name}: invalid point")
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in point):
                raise ValueError(f"{name}: non-finite coordinate")
        for a, b in zip(points, points[1:]):
            d = math.hypot(float(b[0])-float(a[0]), float(b[1])-float(a[1]))
            if d <= 1e-6:
                raise ValueError(f"{name}: zero-length consecutive segment")
            distances.append(d)
        distances.sort()
        percentile = lambda p: distances[math.ceil(p * len(distances)) - 1]
        p95 = percentile(0.95)
        maximum = distances[-1]
        flags = []
        if p95 > p95_limit_m:
            flags.append("P95_SEGMENT_TOO_LONG")
        if maximum > max_limit_m:
            flags.append("MAX_SEGMENT_TOO_LONG")
        results.append({
            "official_gp": name,
            "point_count": len(points),
            "segment_count": len(distances),
            "segment_median_m": round(percentile(0.50), 2),
            "segment_p95_m": round(p95, 2),
            "segment_max_m": round(maximum, 2),
            "sampling_status": "REVIEW_REQUIRED" if flags else "DENSITY_OK",
            "flags": flags,
        })
    return results
