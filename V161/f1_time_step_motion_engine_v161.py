"""V161 — synchronized longitudinal vehicle-motion solver.

This is a deterministic, explicitly parameterized simulation model. It does not
claim to reproduce GPS or a real F1 car. It requires a circuit speed-limit
profile and per-car acceleration/braking limits as inputs; missing data is never
silently fabricated. All 18 cars advance on one common clock and emit the
V160-compatible state fields.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite, sqrt
from typing import Mapping, Sequence

@dataclass(frozen=True)
class TrackSpeedPointV161:
    distance_m: float
    speed_limit_kmh: float

@dataclass(frozen=True)
class CarDynamicsV161:
    car_id: str
    max_accel_mps2: float
    max_brake_mps2: float
    max_speed_kmh: float
    response_s: float = 0.35
    initial_speed_kmh: float = 0.0
    initial_distance_m: float = 0.0
    lateral_error_m: float = 0.0

    def validate(self):
        vals=(self.max_accel_mps2,self.max_brake_mps2,self.max_speed_kmh,
              self.response_s,self.initial_speed_kmh,self.initial_distance_m,self.lateral_error_m)
        if not self.car_id or not all(isfinite(float(x)) for x in vals):
            raise ValueError("Car dynamics require an ID and finite values")
        if min(self.max_accel_mps2,self.max_brake_mps2,self.max_speed_kmh,self.response_s)<=0:
            raise ValueError("Acceleration, braking, maximum speed and response must be positive")
        if self.initial_speed_kmh<0 or self.initial_speed_kmh>self.max_speed_kmh:
            raise ValueError("Initial speed is outside the car's speed envelope")
        if self.initial_distance_m<0 or self.lateral_error_m<0:
            raise ValueError("Initial distance and lateral error cannot be negative")

@dataclass(frozen=True)
class MotionStateV161:
    car_id: str
    distance_m: float
    speed_kmh: float
    throttle_pct: float
    brake_pct: float
    lateral_error_m: float

@dataclass(frozen=True)
class MotionFrameV161:
    timestamp_s: float
    vehicles: Mapping[str, MotionStateV161]

@dataclass(frozen=True)
class MotionRunV161:
    frames: tuple[MotionFrameV161,...]
    circuit_length_m: float
    dt_s: float
    provenance: str = "SIMULATION_GENERATED"

class TrackProfileV161:
    def __init__(self,circuit_length_m: float,points: Sequence[TrackSpeedPointV161]):
        if not isfinite(circuit_length_m) or circuit_length_m<=0:
            raise ValueError("Circuit length must be positive")
        pts=tuple(sorted(points,key=lambda p:p.distance_m))
        if len(pts)<3: raise ValueError("At least three track speed-limit points are required")
        if pts[0].distance_m!=0 or pts[-1].distance_m>=circuit_length_m:
            raise ValueError("Profile must start at zero and remain inside one lap")
        if len({p.distance_m for p in pts})!=len(pts):
            raise ValueError("Track profile distances must be unique")
        for p in pts:
            if not isfinite(p.distance_m) or not isfinite(p.speed_limit_kmh) or p.speed_limit_kmh<=0:
                raise ValueError("Track speed limits must be finite and positive")
        self.length=float(circuit_length_m); self.points=pts
        self.distances=tuple(p.distance_m for p in pts)
        self.limits=tuple(p.speed_limit_kmh/3.6 for p in pts)

    def limit_at(self,distance_m: float) -> float:
        d=distance_m%self.length
        i=0
        while i+1<len(self.distances) and self.distances[i+1]<=d: i+=1
        j=(i+1)%len(self.points)
        x0=self.distances[i]; x1=self.distances[j] if j else 0.0
        if j==0: x1+=self.length
        xx=d if d>=x0 else d+self.length
        q=0.0 if x1==x0 else (xx-x0)/(x1-x0)
        return self.limits[i]+q*(self.limits[j]-self.limits[i])

    def safe_speed(self,distance_m: float,brake_mps2: float,lookahead_m: float=1200.0) -> float:
        # Conservative preview over the upcoming profile points, including wrap.
        current=self.limit_at(distance_m)
        best=current
        base=distance_m%self.length
        for p,limit in zip(self.points,self.limits):
            ahead=(p.distance_m-base)%self.length
            if 1e-9<ahead<=lookahead_m:
                best=min(best,sqrt(max(0.0,limit*limit+2.0*brake_mps2*ahead)))
        return best

def simulate_motion_v161(track: TrackProfileV161,cars: Sequence[CarDynamicsV161],
                         *,duration_s: float,dt_s: float=0.05,
                         max_lateral_error_m: float=0.0) -> MotionRunV161:
    if len(cars)!=18 or len({c.car_id for c in cars})!=18:
        raise ValueError("V161 requires exactly 18 unique cars")
    if not isfinite(duration_s) or not isfinite(dt_s) or duration_s<=0 or not 0<dt_s<=0.25:
        raise ValueError("Duration must be positive and timestep must be in (0, 0.25]")
    if not isfinite(max_lateral_error_m) or max_lateral_error_m<0:
        raise ValueError("Lateral projection error must be non-negative")
    for c in cars:
        c.validate()
        if c.max_speed_kmh/3.6>max(track.limits)*1.5:
            raise ValueError("Car max speed is inconsistent with supplied track envelope")
    states={c.car_id:{"d":c.initial_distance_m,"v":c.initial_speed_kmh/3.6,"th":0.0,"br":0.0,"c":c}
            for c in cars}
    frames=[]
    n=int(duration_s/dt_s)
    for k in range(n+1):
        t=round(k*dt_s,9)
        frame={}
        for cid,s in states.items():
            c=s["c"]
            frame[cid]=MotionStateV161(cid,s["d"]%track.length,s["v"]*3.6,
                s["th"],s["br"],max(c.lateral_error_m,max_lateral_error_m))
        frames.append(MotionFrameV161(t,frame))
        if k==n: break
        for s in states.values():
            c=s["c"]; v=s["v"]; d=s["d"]
            target=min(c.max_speed_kmh/3.6,track.safe_speed(d,c.max_brake_mps2))
            desired=max(-c.max_brake_mps2,min(c.max_accel_mps2,(target-v)/c.response_s))
            v2=max(0.0,min(c.max_speed_kmh/3.6,v+desired*dt_s))
            s["d"] += (v+v2)*0.5*dt_s
            s["v"]=v2
            s["th"]=min(100.0,max(0.0,100.0*max(0.0,desired)/c.max_accel_mps2))
            s["br"]=min(100.0,max(0.0,100.0*max(0.0,-desired)/c.max_brake_mps2))
    return MotionRunV161(tuple(frames),track.length,dt_s)

def to_v160_frames_v161(run: MotionRunV161):
    from V160.f1_physical_motion_bridge_v160 import (
        VehicleMotionStateV160,SynchronizedMotionFrameV160)
    if run.provenance!="SIMULATION_GENERATED":
        raise ValueError("V161 simulation provenance must remain explicit")
    return tuple(SynchronizedMotionFrameV160(f.timestamp_s,{
        cid:VehicleMotionStateV160(v.speed_kmh,v.throttle_pct,v.brake_pct,v.lateral_error_m)
        for cid,v in f.vehicles.items()}) for f in run.frames)

__all__=["TrackSpeedPointV161","CarDynamicsV161","MotionStateV161",
         "MotionFrameV161","MotionRunV161","TrackProfileV161",
         "simulate_motion_v161","to_v160_frames_v161"]
