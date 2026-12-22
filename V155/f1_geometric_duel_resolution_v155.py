"""V155 — measured geometric duel resolution on a passing window.

A pass is complete only when the trailing car at window entry crosses the
window exit before the car that was ahead. Driver ratings are context only.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Mapping, Sequence

try:
    from V92.f1_intralap_window_detector_v92 import TelemetrySampleV92
except ModuleNotFoundError:
    # Preserve compatibility with legacy test runners that put V92/ on sys.path.
    from f1_intralap_window_detector_v92 import TelemetrySampleV92

@dataclass(frozen=True)
class PassingWindowGeometryV155:
    window_id: str
    entry_distance_m: float
    exit_distance_m: float
    max_entry_gap_s: float
    def validate(self):
        if not self.window_id or self.entry_distance_m < 0:
            raise ValueError("Invalid V155 passing-window identity or entry")
        if self.exit_distance_m <= self.entry_distance_m:
            raise ValueError("V155 window exit must follow its entry")
        if self.max_entry_gap_s < 0:
            raise ValueError("V155 maximum entry gap cannot be negative")

@dataclass(frozen=True)
class DriverDuelContextV155:
    car_id: str
    attack_rating: float
    defense_rating: float
    def validate(self):
        if not self.car_id or not all(isfinite(x) and 0 <= x <= 100 for x in (self.attack_rating,self.defense_rating)):
            raise ValueError("V155 driver ratings must be finite values in 0..100")

@dataclass(frozen=True)
class GeometricDuelResultV155:
    lap: int
    window_id: str
    attacker_car_id: str
    defender_car_id: str
    entry_gap_s: float
    exit_order_gap_s: float
    outcome: str
    attack_rating: float
    defense_rating: float
    rating_margin: float
    evidence: str

def _crossing_time(rows: Sequence[TelemetrySampleV92], target: float, max_sample_gap_s: float,
                   max_lateral_error_m: float, minimum_speed_kmh: float):
    ordered=sorted(rows,key=lambda row:row.timestamp_s)
    for a,b in zip(ordered,ordered[1:]):
        dt=b.timestamp_s-a.timestamp_s
        if dt<=0 or dt>max_sample_gap_s: continue
        if a.distance_m<=target<=b.distance_m and b.distance_m>a.distance_m:
            ratio=(target-a.distance_m)/(b.distance_m-a.distance_m)
            speed=a.speed_kmh+ratio*(b.speed_kmh-a.speed_kmh)
            lateral=max(a.lateral_error_m,b.lateral_error_m)
            if speed < minimum_speed_kmh or lateral > max_lateral_error_m:
                return None
            return (a.timestamp_s+ratio*dt, speed, lateral)
    return None

def resolve_geometric_duels_v155(circuit: str, samples: Iterable[TelemetrySampleV92],
        windows: Sequence[PassingWindowGeometryV155], driver_context: Mapping[str,DriverDuelContextV155],
        *, race_laps: int, max_sample_gap_s: float=0.75, max_lateral_error_m: float=12.0,
        minimum_speed_kmh: float=20.0, source: str="SIMULATION_GENERATED"):
    """Resolve duels from entry AND exit crossing order on the same lap."""
    if not circuit.strip() or race_laps<1 or max_sample_gap_s<=0 or max_lateral_error_m<=0 or minimum_speed_kmh<0:
        raise ValueError("Invalid V155 circuit, race distance or telemetry quality limits")
    if source not in {"SIMULATION_GENERATED","REAL_SYNCHRONIZED_TELEMETRY"}: raise ValueError("Unknown V155 telemetry provenance")
    by_car_lap={}
    for sample in samples:
        sample.validate()
        if sample.lap>race_laps: raise ValueError("V155 telemetry lap exceeds race distance")
        by_car_lap.setdefault((sample.car_id,sample.lap),[]).append(sample)
    for key,ctx in driver_context.items():
        ctx.validate()
        if key!=ctx.car_id: raise ValueError("V155 driver context keys must match car IDs")
    results=[]; used_cars=set()
    for window in windows:
        window.validate()
        for lap in range(1,race_laps+1):
            crossings={}
            for (car_id,sample_lap),rows in by_car_lap.items():
                if sample_lap!=lap: continue
                entry=_crossing_time(rows,window.entry_distance_m,max_sample_gap_s,max_lateral_error_m,minimum_speed_kmh)
                exit_=_crossing_time(rows,window.exit_distance_m,max_sample_gap_s,max_lateral_error_m,minimum_speed_kmh)
                if entry is not None and exit_ is not None and exit_[0]>entry[0]: crossings[car_id]=(entry[0],exit_[0])
            ordered=sorted(crossings.items(),key=lambda item:item[1][0])
            for (ahead_id,ahead_times),(behind_id,behind_times) in zip(ordered,ordered[1:]):
                entry_gap=behind_times[0]-ahead_times[0]
                if entry_gap<0 or entry_gap>window.max_entry_gap_s: continue
                pair={(lap,ahead_id),(lap,behind_id)}
                if pair & used_cars: continue
                exit_gap=ahead_times[1]-behind_times[1]
                outcome="PASS_COMPLETED" if exit_gap>0 else "DEFENDED"
                attacker=driver_context.get(behind_id); defender=driver_context.get(ahead_id)
                if attacker is None or defender is None: raise ValueError("V155 missing driver attack/defense context")
                results.append(GeometricDuelResultV155(lap,window.window_id,behind_id,ahead_id,
                    round(entry_gap,6),round(exit_gap,6),outcome,attacker.attack_rating,
                    defender.defense_rating,round(attacker.attack_rating-defender.defense_rating,3),
                    source+"|ENTRY_AND_EXIT_CROSSING_ORDER"))
                used_cars.update(pair); break
    return results

__all__=["PassingWindowGeometryV155","DriverDuelContextV155","GeometricDuelResultV155","resolve_geometric_duels_v155"]
