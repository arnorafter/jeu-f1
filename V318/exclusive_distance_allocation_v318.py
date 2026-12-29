"""V318 — allocation exclusive des distances aux six caractéristiques.

Entrée : intervalles curvilignes [start_m, end_m] candidats par caractéristique.
Sortie : union de distance allouée une seule fois selon priorité V178/V183.
Diagnostic méthodologique uniquement : aucune note ni coefficient n'est calculé.
"""
from __future__ import annotations

FEATURE_PRIORITY = {
    "braking_strong": 0,
    "braking_medium": 0,
    "fast_corner": 1,
    "slow_corner": 1,
    "acceleration_out": 2,
    "relaunch": 2,
}


def allocate_exclusive_distance(candidates, *, tolerance_m=1e-9):
    """Alloue chaque portion couverte à un seul candidat, priorité freinage/courbe/accélération."""
    if tolerance_m < 0:
        raise ValueError("tolerance_m must be non-negative")
    normalized = []
    boundaries = set()
    for item in candidates:
        feature = item["feature"]
        start, end = float(item["start_m"]), float(item["end_m"])
        if feature not in FEATURE_PRIORITY:
            raise ValueError(f"unknown feature: {feature}")
        if start < 0 or end < start:
            raise ValueError("interval bounds must satisfy 0 <= start_m <= end_m")
        if start == end:
            continue
        normalized.append((feature, start, end))
        boundaries.update((start, end))
    points = sorted(boundaries)
    totals = {feature: 0.0 for feature in FEATURE_PRIORITY}
    segments = []
    for left, right in zip(points, points[1:]):
        if right - left <= tolerance_m:
            continue
        midpoint = (left + right) / 2
        active = [feature for feature, start, end in normalized
                  if start <= midpoint < end]
        if not active:
            continue
        winner = min(active, key=lambda f: FEATURE_PRIORITY[f])
        distance = right - left
        totals[winner] += distance
        if segments and segments[-1]["feature"] == winner and abs(segments[-1]["end_m"] - left) <= tolerance_m:
            segments[-1]["end_m"] = right
            segments[-1]["distance_m"] += distance
        else:
            segments.append({"start_m": left, "end_m": right,
                             "feature": winner, "distance_m": distance})
    union_distance = sum(s["distance_m"] for s in segments)
    allocated_distance = sum(totals.values())
    if abs(union_distance - allocated_distance) > max(tolerance_m, 1e-9):
        raise AssertionError("exclusive allocation conservation failed")
    return {
        "distance_by_feature_m": {k: round(v, 9) for k, v in totals.items()},
        "union_distance_m": round(union_distance, 9),
        "allocated_distance_m": round(allocated_distance, 9),
        "overlap_resolved_by_priority": True,
        "segments": segments,
        "diagnostic_only": True,
    }
