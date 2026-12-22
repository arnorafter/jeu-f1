"""V168 — Newtonian longitudinal force balance with a narrow V86 fuel-mass link.

Drive/brake forces and vehicle coefficients remain explicit external inputs.
V86 contributes only its recorded fuel mass by car/lap. No engine-health or
tyre-delta-to-force conversion is invented; clocks and controls remain supplied.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence
from f1_integrated_race_engine_v86 import RaceCarV86, RaceConfigV86, RaceResultV86, simulate_integrated_race_v86

@dataclass(frozen=True)
class VehicleForceParametersV168:
    car_id: str
    dry_mass_kg: float
    drag_area_m2: float
    rolling_resistance_coefficient: float
    max_drive_force_n: float
    max_brake_force_n: float

    def validate(self) -> None:
        values=(self.dry_mass_kg,self.drag_area_m2,self.rolling_resistance_coefficient,
                self.max_drive_force_n,self.max_brake_force_n)
        if not self.car_id or not all(isfinite(x) for x in values):
            raise ValueError("V168 force parameters must be finite and have a car ID")
        if self.dry_mass_kg<=0 or self.drag_area_m2<0 or self.rolling_resistance_coefficient<0:
            raise ValueError("V168 mass must be positive; drag area and rolling resistance non-negative")
        if self.max_drive_force_n<=0 or self.max_brake_force_n<=0:
            raise ValueError("V168 drive and brake force limits must be positive")

@dataclass(frozen=True)
class VehicleForceCommandV168:
    throttle_pct: float
    brake_pct: float
    road_grade: float = 0.0

@dataclass(frozen=True)
class ForceInputFrameV168:
    timestamp_s: float
    lap: int
    commands: Mapping[str, VehicleForceCommandV168]

@dataclass(frozen=True)
class VehicleForceStateV168:
    car_id: str
    distance_m: float
    speed_mps: float
    acceleration_mps2: float
    drive_force_n: float
    brake_force_n: float
    aerodynamic_drag_n: float
    rolling_resistance_n: float
    grade_force_n: float
    fuel_mass_kg: float
    throttle_pct: float
    brake_pct: float

@dataclass(frozen=True)
class ForceBalanceFrameV168:
    timestamp_s: float
    lap: int
    vehicles: Mapping[str, VehicleForceStateV168]

@dataclass(frozen=True)
class V86ForceCoupledResultV168:
    race_result: RaceResultV86
    frames: tuple[ForceBalanceFrameV168, ...]
    car_ids: tuple[str, ...]
    circuit_length_m: float
    dt_s: float
    coupling_status: str
    force_parameter_provenance: str
    motion_provenance: str

def simulate_v86_force_balance_v168(
    cars: Sequence[RaceCarV86], config: RaceConfigV86,
    parameters: Sequence[VehicleForceParametersV168],
    inputs: Sequence[ForceInputFrameV168], *,
    dt_s: float, air_density_kg_m3: float = 1.225,
    gravity_mps2: float = 9.80665,
    force_parameter_provenance: str = "EXTERNAL_ASSUMPTION",
    motion_provenance: str = "SYNTHETIC_COMMANDS",
) -> V86ForceCoupledResultV168:
    """Run V86, then integrate force balance using V86 fuel mass per lap.

    This is a narrow causal link: fuel mass changes total vehicle mass.
    Force commands and force coefficients are supplied, not inferred from V86.
    """
    ids={c.car_id for c in cars}
    if len(cars)!=18 or len(ids)!=18:
        raise ValueError("V168 requires exactly 18 unique V86 cars")
    params={p.car_id:p for p in parameters}
    if len(params)!=18 or set(params)!=ids:
        raise ValueError("V168 parameters must cover exactly the V86 car IDs")
    for p in params.values(): p.validate()
    if not isfinite(dt_s) or not 0<dt_s<=0.25:
        raise ValueError("V168 timestep must be in (0, 0.25]")
    if not isfinite(air_density_kg_m3) or air_density_kg_m3<=0 or not isfinite(gravity_mps2) or gravity_mps2<=0:
        raise ValueError("Air density and gravity must be positive finite values")
    if not inputs:
        raise ValueError("V168 requires explicit time-stamped force commands")
    race=simulate_integrated_race_v86(cars,config)
    fuel={(row.car_id,row.lap):row.fuel_before_kg for row in race.physics_ledger}
    previous_time=None
    for frame in inputs:
        if not isfinite(frame.timestamp_s) or (previous_time is not None and frame.timestamp_s<=previous_time):
            raise ValueError("V168 timestamps must be finite and strictly increasing")
        if not 1<=frame.lap<=config.race_laps:
            raise ValueError("V168 input lap is outside the V86 race")
        if set(frame.commands)!=ids:
            raise ValueError("Every V168 frame must contain the exact V86 car IDs")
        for cmd in frame.commands.values():
            if not all(isfinite(x) for x in (cmd.throttle_pct,cmd.brake_pct,cmd.road_grade)):
                raise ValueError("V168 commands must be finite")
            if not 0<=cmd.throttle_pct<=100 or not 0<=cmd.brake_pct<=100 or abs(cmd.road_grade)>0.25:
                raise ValueError("V168 pedal command or road grade outside supported range")
            if cmd.throttle_pct>0 and cmd.brake_pct>0:
                raise ValueError("V168 does not allow simultaneous throttle and brake")
        previous_time=frame.timestamp_s
    states={cid:{"distance":0.0,"speed":0.0} for cid in ids}
    outputs=[]
    for index,frame in enumerate(inputs):
        if index==0:
            step=0.0
        else:
            step=frame.timestamp_s-inputs[index-1].timestamp_s
            if abs(step-dt_s)>1e-6:
                raise ValueError("V168 frame spacing must match the declared timestep")
        vehicles={}
        for cid,cmd in frame.commands.items():
            p=params[cid]; st=states[cid]
            fuel_mass=fuel[(cid,frame.lap)]
            mass=p.dry_mass_kg+fuel_mass
            v=st["speed"]
            drive=p.max_drive_force_n*cmd.throttle_pct/100.0
            brake=p.max_brake_force_n*cmd.brake_pct/100.0
            drag=0.5*air_density_kg_m3*p.drag_area_m2*v*v
            rolling=p.rolling_resistance_coefficient*mass*gravity_mps2 if v>0 or drive>rolling if False else 0
            # Rolling resistance opposes motion; at rest it is capped by available drive force.
            rolling=p.rolling_resistance_coefficient*mass*gravity_mps2
            grade=mass*gravity_mps2*cmd.road_grade
            net=drive-brake-drag-rolling-grade
            if v<=0 and net<0:
                acceleration=0.0; v2=0.0
            else:
                acceleration=net/mass
                v2=max(0.0,v+acceleration*step)
            st["distance"]+=(v+v2)*0.5*step
            st["speed"]=v2
            vehicles[cid]=VehicleForceStateV168(cid,round(st["distance"],5),round(v2,6),
                round(acceleration,6),round(drive,3),round(brake,3),round(drag,3),
                round(rolling,3),round(grade,3),round(fuel_mass,6),cmd.throttle_pct,cmd.brake_pct)
        outputs.append(ForceBalanceFrameV168(frame.timestamp_s,frame.lap,vehicles))
    return V86ForceCoupledResultV168(race,tuple(outputs),tuple(sorted(ids)),
        config.circuit.lap_distance_km*1000.0,dt_s,
        "V86_FUEL_MASS_LINKED; DRIVE_BRAKE_AND_RESISTANCE_PARAMETERS_EXTERNAL",
        force_parameter_provenance,motion_provenance)

__all__=["VehicleForceParametersV168","VehicleForceCommandV168","ForceInputFrameV168",
         "VehicleForceStateV168","ForceBalanceFrameV168","V86ForceCoupledResultV168",
         "simulate_v86_force_balance_v168"]
