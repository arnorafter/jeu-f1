"""V302 — precise readiness audit for neutral circuit chronos and driver pace."""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V275.circuit_base_chrono_binding_v275 import build_circuit_base_chrono_by_gp_v275


def audit_neutral_base_chronos_v302() -> dict[str, Any]:
    """Verify the existing 18 neutral circuit chronos without calibrating driver pace."""
    chronos = build_circuit_base_chrono_by_gp_v275()
    if tuple(chronos) != OFFICIAL_GPS or len(chronos) != 18:
        raise ValueError("V302 requires exactly 18 neutral chronos in official Grand Prix order")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0 for value in chronos.values()):
        raise ValueError("V302 found an invalid neutral circuit chrono")
    return {
        "version": "V302",
        "status": "available",
        "source": "V130/V132 via V275",
        "base_chrono_count": len(chronos),
        "grand_prix_order": list(OFFICIAL_GPS),
        "driver_pace_status": "missing",
        "driver_pace_reason": "No approved driver-characteristics-to-seconds calibration is connected.",
    }


__all__ = ["audit_neutral_base_chronos_v302"]
