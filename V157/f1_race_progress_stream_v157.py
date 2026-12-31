"""V157 — explicit per-car intra-lap progress stream contract.

V157 does not synthesize positions from lap times. It accepts timestamped
progress ticks from a race runtime and adapts them to the V92 telemetry schema.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Sequence
from f1_intralap_window_detector_v92 import TelemetrySampleV92

@dataclass(frozen=True)
class CarProgressTickV157:
    car_id: str
    lap: int
    timestamp_s: float
    distance_m: float
    speed_kmh: float
    throttle_pct: float
    brake_pct: float
    lateral_error_m: float = 0.0
    # Signed offset from the centreline: +right, -left; None means unavailable.
    lateral_offset_m: float | None = None

    def validate(self, circuit_length_m: float) -> None:
        values=(self.timestamp_s,self.distance_m,self.speed_kmh,self.throttle_pct,
                self.brake_pct,self.lateral_error_m)
        if self.lateral_offset_m is not None and not isfinite(float(self.lateral_offset_m)):
            raise ValueError("V157 signed lateral offset must be finite when supplied")
        if not self.car_id.strip() or self.lap < 1 or not all(isfinite(float(v)) for v in values):
            raise ValueError("Invalid V157 tick identity or numeric value")
        if self.timestamp_s < 0 or not 0 <= self.distance_m <= circuit_length_m:
            raise ValueError("V157 timestamp or within-lap distance outside bounds")
        if self.speed_kmh < 0 or self.lateral_error_m < 0:
            raise ValueError("V157 speed and lateral error cannot be negative")
        if not 0 <= self.throttle_pct <= 100 or not 0 <= self.brake_pct <= 100:
            raise ValueError("V157 throttle and brake must be percentages")

@dataclass(frozen=True)
class ProgressStreamV157:
    circuit: str
    circuit_length_m: float
    car_ids: tuple[str, ...]
    ticks: tuple[CarProgressTickV157, ...]
    provenance: str

    def validate(self) -> None:
        if not self.circuit.strip() or not isfinite(self.circuit_length_m) or self.circuit_length_m <= 0:
            raise ValueError("V157 requires a named circuit and positive measured length")
        if len(self.car_ids) != 18 or len(set(self.car_ids)) != 18 or any(not x.strip() for x in self.car_ids):
            raise ValueError("V157 requires exactly 18 unique car IDs")
        if self.provenance not in {"SIMULATION_GENERATED","REAL_SYNCHRONIZED_TELEMETRY"}:
            raise ValueError("Unknown V157 provenance")
        if not self.ticks:
            raise ValueError("V157 progress stream cannot be empty")
        known=set(self.car_ids)
        previous={}
        for tick in sorted(self.ticks,key=lambda x:(x.car_id,x.lap,x.timestamp_s)):
            tick.validate(self.circuit_length_m)
            if tick.car_id not in known:
                raise ValueError("V157 tick references a car outside the 18-car grid")
            key=(tick.car_id,tick.lap)
            prior=previous.get(key)
            if prior is not None:
                if tick.timestamp_s <= prior.timestamp_s:
                    raise ValueError("V157 timestamps must increase per car and lap")
                if tick.distance_m <= prior.distance_m:
                    raise ValueError("V157 distance must increase within each lap")
            previous[key]=tick

def to_v92_samples_v157(stream: ProgressStreamV157) -> list[TelemetrySampleV92]:
    """Adapt explicit runtime ticks; never infer or interpolate missing motion."""
    stream.validate()
    return [TelemetrySampleV92(t.car_id,t.lap,t.timestamp_s,t.distance_m,t.speed_kmh,
                               t.throttle_pct,t.brake_pct,t.lateral_error_m,t.lateral_offset_m)
            for t in sorted(stream.ticks,key=lambda x:(x.timestamp_s,x.car_id))]

__all__=["CarProgressTickV157","ProgressStreamV157","to_v92_samples_v157"]
