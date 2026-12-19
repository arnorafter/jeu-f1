"""V91 — end-to-end V91 lap counters to V87 Safety Car field control."""
from __future__ import annotations

from f1_integrated_race_engine_v91 import RaceResultV91
from f1_safety_car_control_v87 import SCFrame
from f1_safety_car_v86_bridge_v89 import SafetyCarV86BridgeV89


class RaceControlSessionV91:
    """Select one leader-clock snapshot and pass per-car lap counters to V89."""

    def __init__(self, bridge: SafetyCarV86BridgeV89 | None = None):
        self.bridge = bridge or SafetyCarV86BridgeV89()

    @staticmethod
    def snapshot(result: RaceResultV91, lap: int):
        if not isinstance(lap, int) or lap < 1:
            raise ValueError("lap must be a positive integer")
        rows = tuple(row for row in result.lap_standings if row.lap == lap)
        if len(rows) != 18:
            raise ValueError("V91 requires exactly 18 standings rows for the selected simulation lap")
        if len({row.car_id for row in rows}) != 18:
            raise ValueError("V91 snapshot must contain 18 unique cars")
        if any(not 0 <= row.completed_laps <= lap for row in rows):
            raise ValueError("V91 snapshot contains an invalid individual lap counter")
        return rows

    def deploy(self, result: RaceResultV91, lap: int) -> SCFrame:
        return self.bridge.deploy(self.snapshot(result, lap))

    def form_queue(self, result: RaceResultV91, lap: int) -> SCFrame:
        return self.bridge.form_queue(self.snapshot(result, lap))

    def release_lapped_cars(self, result: RaceResultV91, lap: int, *, enabled: bool) -> SCFrame:
        return self.bridge.release_lapped_cars(self.snapshot(result, lap), enabled=enabled)

    def call_in(self, result: RaceResultV91, lap: int) -> SCFrame:
        return self.bridge.call_in(self.snapshot(result, lap))

    def restart(self, result: RaceResultV91, lap: int) -> SCFrame:
        return self.bridge.restart(self.snapshot(result, lap))


__all__ = ["RaceControlSessionV91"]
