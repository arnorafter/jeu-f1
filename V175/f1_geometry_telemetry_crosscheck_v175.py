"""V175 cross-check: geometry-derived demand vs observed circuit telemetry."""
from __future__ import annotations
from typing import Any


def _pearson(x: list[float], y: list[float]) -> float:
    if len(x) != len(y) or len(x) < 3:
        raise ValueError("Pearson correlation requires equal vectors with at least 3 pairs")
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    dx = [v - mx for v in x]
    dy = [v - my for v in y]
    denom = (sum(v*v for v in dx) * sum(v*v for v in dy)) ** 0.5
    if denom == 0:
        raise ValueError("Correlation undefined for a constant vector")
    return sum(a*b for a, b in zip(dx, dy)) / denom


def audit_geometry_telemetry_crosscheck_v175(data: dict[str, Any]) -> dict[str, Any]:
    rows = data["rows"]
    if len(rows) != 13 or data["scope"]["continuous_circuits"] != 13:
        raise ValueError("V175 requires the 13 continuous-telemetry circuits")
    if len({r["circuit"] for r in rows}) != 13:
        raise ValueError("V175 circuit rows must be unique")
    brake_x = [float(r["geometry_braking_exposure_pct"]) for r in rows]
    brake_y = [float(r["measured_brake_active_distance_pct"]) for r in rows]
    accel_x = [float(r["geometry_acceleration_exposure_pct"]) for r in rows]
    accel_y = [float(r["measured_full_throttle_distance_pct"]) for r in rows]
    brake_r = _pearson(brake_x, brake_y)
    accel_r = _pearson(accel_x, accel_y)
    if abs(brake_r - data["correlations"]["braking"]["pearson_r"]) > 1e-6:
        raise ValueError("Braking correlation does not reconcile with the source audit")
    if abs(accel_r - data["correlations"]["acceleration"]["pearson_r"]) > 1e-6:
        raise ValueError("Acceleration correlation does not reconcile with the source audit")
    if data["conclusion"]["coefficients_optimized_or_modified"] or data["conclusion"]["pilot_seconds_calculated"]:
        raise ValueError("V175 must remain a diagnostic; no coefficients or pilot seconds")
    return {
        "circuits": len(rows),
        "braking_pearson_r": brake_r,
        "acceleration_pearson_r": accel_r,
        "braking_p_value": data["correlations"]["braking"]["pearson_p"],
        "acceleration_p_value": data["correlations"]["acceleration"]["pearson_p"],
        "coefficients_modified": False,
        "pilot_seconds_calculated": False,
    }


__all__ = ["audit_geometry_telemetry_crosscheck_v175"]
