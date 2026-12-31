"""V92 intra-lap geometric passing-window detector.

Telemetry input must be synchronized on one session clock and mapped to
cumulative circuit progress in metres on the exact layout/direction. The
detector interpolates each car's window-entry time and emits only measured
pair crossings. It does not infer a crossing from lap standings.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import hypot, isfinite
import csv
from pathlib import Path
from typing import Iterable, Sequence

@dataclass(frozen=True)
class PassWindowV92:
    circuit: str
    window_id: str
    entry_distance_m: float
    opportunity_strength: float
    max_gap_s: float
    estimated_relative_gain_s: float
    race_eligible: bool
    calibration_status: str

@dataclass(frozen=True)
class TelemetrySampleV92:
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
    def validate(self):
        vals=(self.timestamp_s,self.distance_m,self.speed_kmh,self.throttle_pct,self.brake_pct,self.lateral_error_m)
        if not self.car_id or self.lap < 1 or not all(isfinite(float(v)) for v in vals):
            raise ValueError("Invalid telemetry identity, lap or numeric sample")
        if self.distance_m < 0 or self.speed_kmh < 0 or self.lateral_error_m < 0:
            raise ValueError("Negative progress, speed or projection error")
        if self.lateral_offset_m is not None and not isfinite(float(self.lateral_offset_m)):
            raise ValueError("Signed lateral offset must be finite when supplied")
        if False:
            raise ValueError("Negative progress, speed or projection error")
        if not 0 <= self.throttle_pct <= 100 or not 0 <= self.brake_pct <= 100:
            raise ValueError("Throttle/brake must be percentages")

@dataclass(frozen=True)
class WindowCrossingV92:
    lap: int
    circuit: str
    window_id: str
    attacker_car_id: str
    defender_car_id: str
    observed_gap_s: float
    crossing_source: str = "V92_POSITION_TELEMETRY_INTERPOLATION"

def load_windows_v92(path: str | Path) -> list[PassWindowV92]:
    out=[]
    with open(path,newline="",encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            out.append(PassWindowV92(r["circuit"],r["window_id"],float(r["entry_distance_m"]),
                float(r["opportunity_strength"]),float(r["max_gap_s"]),float(r["estimated_relative_gain_s"]),
                r["race_eligible"].lower()=="true",r["calibration_status"]))
    if not out: raise ValueError("Empty passing-window catalogue")
    return out

def project_xy_to_centerline_distance_v92(x_m: float,y_m: float,centerline_xy: Sequence[tuple[float,float]]):
    if len(centerline_xy)<2: raise ValueError("Centerline requires at least two XY points")
    cumulative=0.0; best=None
    for a,b in zip(centerline_xy,centerline_xy[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]; seg2=dx*dx+dy*dy; seg=seg2**0.5
        if seg==0: continue
        t=max(0.0,min(1.0,((x_m-a[0])*dx+(y_m-a[1])*dy)/seg2))
        err=hypot(x_m-(a[0]+t*dx),y_m-(a[1]+t*dy))
        candidate=(cumulative+t*seg,err)
        if best is None or err<best[1]: best=candidate
        cumulative+=seg
    if best is None: raise ValueError("Centerline has no non-zero segments")
    return best

def _crossing_time(rows,target,max_sample_gap_s):
    rows=sorted(rows,key=lambda x:x.timestamp_s)
    for a,b in zip(rows,rows[1:]):
        dt=b.timestamp_s-a.timestamp_s
        if dt<=0 or dt>max_sample_gap_s or not (a.distance_m<=target<=b.distance_m) or b.distance_m<=a.distance_m: continue
        q=(target-a.distance_m)/(b.distance_m-a.distance_m)
        return (a.timestamp_s+q*dt,a.speed_kmh+q*(b.speed_kmh-a.speed_kmh),max(a.lateral_error_m,b.lateral_error_m))
    return None

def detect_window_crossings_v92(circuit: str,samples: Iterable[TelemetrySampleV92],windows: Sequence[PassWindowV92],
        *,race_laps: int,max_sample_gap_s: float=0.75,max_lateral_error_m: float=12.0,minimum_speed_kmh: float=20.0):
    if race_laps<1 or max_sample_gap_s<=0 or max_lateral_error_m<=0 or minimum_speed_kmh<0:
        raise ValueError("Invalid detector limits")
    by_car_lap={}
    for s in samples:
        s.validate()
        if s.lap>race_laps: raise ValueError("Telemetry lap exceeds race distance")
        by_car_lap.setdefault((s.car_id,s.lap),[]).append(s)
    catalogue=[w for w in windows if w.circuit==circuit and w.race_eligible]
    if not catalogue: raise ValueError(f"No eligible windows for {circuit}")
    result=[]; used_windows=set(); used_cars=set()
    for w in sorted(catalogue,key=lambda x:x.entry_distance_m):
        for lap in range(1,race_laps+1):
            times=[]
            for (car,lap_no),rows in by_car_lap.items():
                if lap_no!=lap: continue
                crossing=_crossing_time(rows,w.entry_distance_m,max_sample_gap_s)
                if crossing is None: continue
                t,speed,lateral=crossing
                if speed<minimum_speed_kmh or lateral>max_lateral_error_m: continue
                times.append((t,car,len(rows)))
            times.sort()
            for ahead,behind in zip(times,times[1:]):
                gap=behind[0]-ahead[0]
                if gap<0 or gap>w.max_gap_s: continue
                wk=(lap,w.window_id); ak=(lap,behind[1]); dk=(lap,ahead[1])
                if wk in used_windows or ak in used_cars or dk in used_cars: continue
                result.append(WindowCrossingV92(lap,circuit,w.window_id,behind[1],ahead[1],round(gap,6)))
                used_windows.add(wk); used_cars.update((ak,dk)); break
    return result

def to_v55_opportunities_v92(crossings: Sequence[WindowCrossingV92],windows: Sequence[PassWindowV92]):
    """Optional adapter; V55 rechecks adjacency, live gap and one-place limits."""
    from f1_duel_race_control_v55 import DuelOpportunityV55
    by_id={w.window_id:w for w in windows}
    out=[]
    for c in crossings:
        w=by_id.get(c.window_id)
        if w is None or not w.race_eligible or c.observed_gap_s>w.max_gap_s:
            raise ValueError("Crossing is not backed by an eligible measured window")
        out.append(DuelOpportunityV55(c.lap,c.attacker_car_id,c.defender_car_id,c.window_id,
            w.opportunity_strength,w.max_gap_s,w.estimated_relative_gain_s,
            w.calibration_status+"|"+c.crossing_source))
    return out

__all__=["PassWindowV92","TelemetrySampleV92","WindowCrossingV92","load_windows_v92",
         "project_xy_to_centerline_distance_v92","detect_window_crossings_v92","to_v55_opportunities_v92"]
