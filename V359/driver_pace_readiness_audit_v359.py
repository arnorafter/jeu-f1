"""V359 — readiness evidence for the frozen driver-pace calibration.

This audit reports the already approved V318 calibration and its V319 engine
bridge. It does not recalculate, tune, or modify any frozen coefficient/profile.
"""
from __future__ import annotations

from typing import Any

from V318.driver_chronometry_frozen_v318 import audit_frozen_calibration_v318
from V319.frozen_driver_grid_bridge_v319 import VERSION as DRIVER_BRIDGE_VERSION_V359

VERSION = "V359"


def audit_driver_pace_readiness_v359() -> dict[str, Any]:
    calibration = audit_frozen_calibration_v318()
    expected = {
        "version": "V318",
        "status": "user_approved_frozen",
        "driver_count": 18,
        "gp_count": 18,
        "driver_gp_rows": 324,
        "production_calibration_frozen": True,
    }
    for key, value in expected.items():
        if calibration.get(key) != value:
            raise ValueError(f"V359 frozen driver calibration has invalid {key}")

    if DRIVER_BRIDGE_VERSION_V359 != "V319":
        raise ValueError("V359 requires the V319 production bridge")

    return {
        "version": VERSION,
        "status": "available",
        "calibration_version": "V318",
        "bridge_version": DRIVER_BRIDGE_VERSION_V359,
        "driver_count": calibration["driver_count"],
        "gp_count": calibration["gp_count"],
        "driver_gp_rows": calibration["driver_gp_rows"],
        "production_calibration_frozen": True,
        "reflexes_excluded_from_chronometry": True,
        "note": (
            "V318 frozen driver pace is applied through V319 in the V103 season "
            "simulation and V261 live-race paths. No calibration values are changed."
        ),
    }


__all__ = ["VERSION", "audit_driver_pace_readiness_v359"]
