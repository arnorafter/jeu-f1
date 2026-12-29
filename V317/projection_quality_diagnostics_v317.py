"""V317 — diagnostics de qualité de projection GPS sur ligne centrale.

Outil autonome de contrôle. Les métriques décrivent les séries fournies et ne
déduisent aucun résultat de télémétrie réelle en l'absence des archives brutes.
"""
from __future__ import annotations

import math
from typing import Iterable


def diagnose_projection(
    projected_s: Iterable[float],
    projection_distance_m: Iterable[float],
    centreline_length_m: float,
    *,
    plateau_epsilon_m: float = 0.05,
    large_step_fraction: float = 0.25,
) -> dict:
    """Mesure continuité, plateaux, couverture et résidus d'une projection.

    projected_s doit être la distance curviligne déroulée, dans l'ordre temporel.
    Les seuils sont des seuils de signalement, pas des corrections automatiques.
    """
    s = [float(x) for x in projected_s]
    residuals = [float(x) for x in projection_distance_m]
    length = float(centreline_length_m)
    if len(s) != len(residuals):
        raise ValueError("projected_s and projection_distance_m must have equal lengths")
    if len(s) < 2:
        raise ValueError("at least two projection samples are required")
    if not math.isfinite(length) or length <= 0:
        raise ValueError("centreline_length_m must be finite and positive")
    if not all(math.isfinite(x) for x in s + residuals):
        raise ValueError("projection samples must be finite")
    if any(x < 0 for x in residuals):
        raise ValueError("projection distances cannot be negative")
    if plateau_epsilon_m < 0 or large_step_fraction <= 0:
        raise ValueError("diagnostic thresholds must be positive")

    steps = [b - a for a, b in zip(s, s[1:])]
    positive = [x for x in steps if x > plateau_epsilon_m]
    plateaus = sum(x <= plateau_epsilon_m for x in steps)
    backwards = sum(x < -plateau_epsilon_m for x in steps)
    large_steps = sum(x > length * large_step_fraction for x in steps)
    span = max(s) - min(s)
    rmse = math.sqrt(sum(x * x for x in residuals) / len(residuals))
    ordered = backwards == 0
    flags = []
    if plateaus:
        flags.append("projection_plateaus")
    if backwards:
        flags.append("backward_progression")
    if large_steps:
        flags.append("large_projected_steps")
    if span < 0.75 * length:
        flags.append("low_lap_distance_coverage")
    if rmse > 15.0:
        flags.append("high_projection_residual")

    return {
        "sample_count": len(s),
        "interval_count": len(steps),
        "plateau_count": plateaus,
        "plateau_share_pct": round(100.0 * plateaus / len(steps), 3),
        "backward_step_count": backwards,
        "large_step_count": large_steps,
        "positive_step_count": len(positive),
        "projected_span_m": round(span, 3),
        "centreline_length_m": round(length, 3),
        "lap_distance_coverage_pct": round(100.0 * span / length, 3),
        "projection_residual_rmse_m": round(rmse, 3),
        "progression_non_decreasing": ordered,
        "flags": flags,
        "diagnostic_only": True,
    }
