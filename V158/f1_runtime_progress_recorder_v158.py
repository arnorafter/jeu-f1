"""V158 — recorder for genuine synchronized intra-lap runtime snapshots.

Snapshots share one global timestamp and may contain the cars active at that
instant (1–18). Each car carries its own lap counter. No motion is synthesized.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import isfinite

try:
    from V157.f1_race_progress_stream_v157 import CarProgressTickV157, ProgressStreamV157
except ModuleNotFoundError:
    from f1_race_progress_stream_v157 import CarProgressTickV157, ProgressStreamV157


@dataclass(frozen=True)
class RuntimeCarStateV158:
    car_id: str
    lap: int
    distance_m: float
    speed_kmh: float
    throttle_pct: float
    brake_pct: float
    lateral_error_m: float = 0.0
    # Signed offset from the centreline: +right, -left; None means unavailable.
    lateral_offset_m: float | None = None


@dataclass(frozen=True)
class RuntimeSnapshotV158:
    timestamp_s: float
    cars: tuple[RuntimeCarStateV158, ...]


@dataclass
class RaceProgressRecorderV158:
    circuit: str
    circuit_length_m: float
    car_ids: tuple[str, ...]
    provenance: str = "SIMULATION_GENERATED"
    _ticks: list[CarProgressTickV157] = field(default_factory=list, init=False)
    _last: dict[str, tuple[int, float, float]] = field(default_factory=dict, init=False)
    _last_timestamp: float = field(default=-1.0, init=False)

    def __post_init__(self) -> None:
        if not self.circuit.strip() or not isfinite(self.circuit_length_m) or self.circuit_length_m <= 0:
            raise ValueError("V158 requires a circuit and positive circuit length")
        if len(self.car_ids) != 18 or len(set(self.car_ids)) != 18 or any(not x.strip() for x in self.car_ids):
            raise ValueError("V158 requires exactly 18 unique car IDs")
        if self.provenance not in {"SIMULATION_GENERATED", "REAL_SYNCHRONIZED_TELEMETRY"}:
            raise ValueError("Unknown V158 provenance")

    def record_snapshot(self, snapshot: RuntimeSnapshotV158) -> None:
        if not isfinite(snapshot.timestamp_s) or snapshot.timestamp_s < 0:
            raise ValueError("Invalid V158 timestamp")
        if snapshot.timestamp_s <= self._last_timestamp:
            raise ValueError("V158 snapshot timestamps must increase globally")
        rows = snapshot.cars
        row_ids = [row.car_id for row in rows]
        if not rows or len(rows) > 18 or len(set(row_ids)) != len(row_ids):
            raise ValueError("V158 snapshot must contain 1–18 unique active cars")
        if not set(row_ids).issubset(set(self.car_ids)):
            raise ValueError("V158 snapshot contains an unknown car")
        staged: list[CarProgressTickV157] = []
        for row in rows:
            tick = CarProgressTickV157(
                row.car_id, row.lap, snapshot.timestamp_s, row.distance_m,
                row.speed_kmh, row.throttle_pct, row.brake_pct, row.lateral_error_m,
                row.lateral_offset_m,
            )
            tick.validate(self.circuit_length_m)
            prior = self._last.get(row.car_id)
            if prior is not None:
                prior_lap, prior_time, prior_distance = prior
                if snapshot.timestamp_s <= prior_time:
                    raise ValueError("V158 car timestamps must increase")
                if row.lap < prior_lap or row.lap > prior_lap + 1:
                    raise ValueError("V158 per-car lap sequence cannot skip or reverse")
                if row.lap == prior_lap and row.distance_m <= prior_distance:
                    raise ValueError("V158 distance must increase within each car's lap")
                if row.lap == prior_lap + 1 and row.distance_m >= prior_distance:
                    raise ValueError("V158 distance must reset at a per-car lap transition")
            staged.append(tick)
        # Commit atomically only after all 18 rows validate.
        self._ticks.extend(staged)
        for row in rows:
            self._last[row.car_id] = (row.lap, snapshot.timestamp_s, row.distance_m)
        self._last_timestamp = snapshot.timestamp_s

    def build_stream(self) -> ProgressStreamV157:
        if not self._ticks:
            raise ValueError("V158 cannot build an empty progress stream")
        stream = ProgressStreamV157(
            self.circuit, self.circuit_length_m, self.car_ids,
            tuple(self._ticks), self.provenance,
        )
        stream.validate()
        return stream


__all__ = ["RuntimeCarStateV158", "RuntimeSnapshotV158", "RaceProgressRecorderV158"]
