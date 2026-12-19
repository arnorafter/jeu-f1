"""V90 — race-session adapter joining V86 lap results to V87 Safety Car control.

This layer consumes actual RaceResultV86.lap_standings snapshots. V86 currently
advances all active cars once per simulation lap, so this adapter intentionally
does not fabricate individual lap counters or claim that lapped-car release is
integrated. The V89 capability remains available for a future authoritative
per-car lap-state provider.
"""
from __future__ import annotations

from f1_integrated_race_engine_v86 import RaceResultV86
from f1_safety_car_control_v87 import SCFrame, SafetyCarControllerV87
from f1_safety_car_v86_bridge_v88 import SafetyCarV86BridgeV88


class RaceControlSessionV90:
    """Apply explicit Safety Car transitions to a selected V86 race snapshot."""

    def __init__(self, bridge: SafetyCarV86BridgeV88 | None = None):
        self.bridge = bridge or SafetyCarV86BridgeV88()

    @staticmethod
    def snapshot(result: RaceResultV86, lap: int):
        if not isinstance(lap, int) or lap < 1:
            raise ValueError("lap must be a positive integer")
        rows = tuple(row for row in result.lap_standings if row.lap == lap)
        if len(rows) != 18:
            raise ValueError("V90 requires exactly 18 V86 standings rows for the selected lap")
        if len({row.car_id for row in rows}) != 18:
            raise ValueError("V86 snapshot must contain 18 unique cars")
        return rows

    def deploy(self, result: RaceResultV86, lap: int) -> SCFrame:
        return self.bridge.deploy(self.snapshot(result, lap))

    def form_queue(self, result: RaceResultV86, lap: int) -> SCFrame:
        return self.bridge.form_queue(self.snapshot(result, lap))

    def call_in(self, result: RaceResultV86, lap: int) -> SCFrame:
        return self.bridge.call_in(self.snapshot(result, lap))

    def restart(self, result: RaceResultV86, lap: int) -> SCFrame:
        return self.bridge.restart(self.snapshot(result, lap))


__all__ = ["RaceControlSessionV90"]
