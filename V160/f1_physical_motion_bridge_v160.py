"""V160 — physically consistent bridge from synchronized vehicle motion to V92 telemetry.

This module does NOT synthesize speed, throttle, brake, or lateral projection.
Those values must come from a vehicle-motion solver. It integrates supplied
speed samples with the trapezoidal rule to obtain per-car circuit progress.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import floor, isclose, isfinite
from typing import Mapping, Sequence

@dataclass(frozen=True)
class VehicleMotionStateV160:
    speed_kmh: float
    throttle_pct: float
    brake_pct: float
    lateral_error_m: float

    def validate(self) -> None:
        values = (self.speed_kmh, self.throttle_pct, self.brake_pct, self.lateral_error_m)
        if not all(isfinite(float(v)) for v in values):
            raise ValueError("Motion state values must be finite")
        if self.speed_kmh < 0:
            raise ValueError("Race motion speed cannot be negative")
        if not 0 <= self.throttle_pct <= 100 or not 0 <= self.brake_pct <= 100:
            raise ValueError("Throttle and brake must be percentages in 0..100")
        if self.lateral_error_m < 0:
            raise ValueError("Lateral projection error cannot be negative")

@dataclass(frozen=True)
class SynchronizedMotionFrameV160:
    timestamp_s: float
    vehicles: Mapping[str, VehicleMotionStateV160]

@dataclass(frozen=True)
class IntraLapSampleV160:
    car_id: str
    lap: int
    timestamp_s: float
    distance_m: float
    speed_kmh: float
    throttle_pct: float
    brake_pct: float
    lateral_error_m: float

    def to_v92(self):
        from V92.f1_intralap_window_detector_v92 import TelemetrySampleV92
        return TelemetrySampleV92(
            self.car_id, self.lap, self.timestamp_s, self.distance_m,
            self.speed_kmh, self.throttle_pct, self.brake_pct, self.lateral_error_m,
        )

@dataclass(frozen=True)
class MotionBridgeResultV160:
    samples: tuple[IntraLapSampleV160, ...]
    provenance: str
    circuit_length_m: float
    tick_count: int

class PhysicalMotionBridgeV160:
    """Integrate real solver outputs; never infer motion from lap-time standings."""

    def __init__(self, car_ids: Sequence[str], circuit_length_m: float,
                 initial_distance_m: Mapping[str, float] | None = None):
        ids = tuple(car_ids)
        if len(ids) != 18 or len(set(ids)) != 18 or any(not x for x in ids):
            raise ValueError("V160 requires exactly 18 unique non-empty car IDs")
        if not isfinite(circuit_length_m) or circuit_length_m <= 0:
            raise ValueError("Circuit length must be positive and finite")
        initial = dict(initial_distance_m or {car_id: 0.0 for car_id in ids})
        if set(initial) != set(ids):
            raise ValueError("Initial progress must contain exactly the 18 car IDs")
        if any(not isfinite(float(v)) or v < 0 for v in initial.values()):
            raise ValueError("Initial cumulative progress must be finite and non-negative")
        self.car_ids = ids
        self.circuit_length_m = float(circuit_length_m)
        self.total_distance = {k: float(v) for k, v in initial.items()}
        self.previous_speed_mps: dict[str, float] | None = None
        self.previous_timestamp_s: float | None = None
        self._samples: list[IntraLapSampleV160] = []
        self._ticks = 0

    def push(self, frame: SynchronizedMotionFrameV160) -> tuple[IntraLapSampleV160, ...]:
        if not isfinite(frame.timestamp_s):
            raise ValueError("Frame timestamp must be finite")
        if set(frame.vehicles) != set(self.car_ids):
            raise ValueError("Every synchronized frame must contain exactly the 18 expected cars")
        for state in frame.vehicles.values():
            state.validate()
        if self.previous_timestamp_s is not None:
            dt = frame.timestamp_s - self.previous_timestamp_s
            if dt <= 0:
                raise ValueError("Global frame timestamps must increase strictly")
            if dt > 0.75:
                raise ValueError("Motion sampling gap exceeds 0.75 seconds")
        else:
            dt = 0.0

        speeds = {car_id: frame.vehicles[car_id].speed_kmh / 3.6 for car_id in self.car_ids}
        if self.previous_speed_mps is not None:
            for car_id in self.car_ids:
                self.total_distance[car_id] += (
                    (self.previous_speed_mps[car_id] + speeds[car_id]) * 0.5 * dt
                )

        snapshot = []
        for car_id in self.car_ids:
            state = frame.vehicles[car_id]
            total = self.total_distance[car_id]
            quotient = total / self.circuit_length_m
            nearest_boundary = round(quotient)
            if isclose(total, nearest_boundary * self.circuit_length_m, rel_tol=0.0, abs_tol=1e-6):
                lap = int(nearest_boundary) + 1
                distance = 0.0
            else:
                lap = floor(quotient) + 1
                distance = total - (lap - 1) * self.circuit_length_m
            sample = IntraLapSampleV160(
                car_id, lap, float(frame.timestamp_s), round(distance, 6),
                state.speed_kmh, state.throttle_pct, state.brake_pct,
                state.lateral_error_m,
            )
            snapshot.append(sample)

        self.previous_speed_mps = speeds
        self.previous_timestamp_s = float(frame.timestamp_s)
        self._ticks += 1
        self._samples.extend(snapshot)
        return tuple(snapshot)

    def finish(self) -> MotionBridgeResultV160:
        if self._ticks < 2:
            raise ValueError("At least two synchronized motion frames are required to integrate progress")
        return MotionBridgeResultV160(tuple(self._samples), "SIMULATION_GENERATED",
                                      self.circuit_length_m, self._ticks)

def to_v92_samples_v160(result: MotionBridgeResultV160):
    if result.provenance != "SIMULATION_GENERATED":
        raise ValueError("V160 provenance must remain explicit")
    return tuple(sample.to_v92() for sample in result.samples)

__all__ = [
    "VehicleMotionStateV160", "SynchronizedMotionFrameV160",
    "IntraLapSampleV160", "MotionBridgeResultV160",
    "PhysicalMotionBridgeV160", "to_v92_samples_v160",
]
