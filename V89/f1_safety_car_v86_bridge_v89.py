"""V89 — complete V86 snapshot adapter for the V87 Safety Car controller.

Adds the lapped-car release transition omitted by V88. This remains a
race-control adapter: it does not invent spatial gaps, pace, or retirements.
"""
from __future__ import annotations

from typing import Iterable, Protocol

from f1_safety_car_control_v87 import SCFrame
from f1_safety_car_v86_bridge_v88 import SafetyCarV86BridgeV88, V86Standing, cars_from_v86_snapshot


class SafetyCarV86BridgeV89(SafetyCarV86BridgeV88):
    """V88 bridge plus the explicit lapped-car release operation."""

    def release_lapped_cars(self, rows: Iterable[V86Standing], *, enabled: bool) -> SCFrame:
        if not isinstance(enabled, bool):
            raise TypeError("enabled must be an explicit boolean race-control decision")
        cars = cars_from_v86_snapshot(rows)
        return self.controller.release_lapped_cars(cars, enabled=enabled)


__all__ = ["SafetyCarV86BridgeV89"]
