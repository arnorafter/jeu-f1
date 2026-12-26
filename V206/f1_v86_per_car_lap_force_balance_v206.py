"""V206 — per-car lap attribution for V86 fuel-linked time-step forces.

V168 assigns one lap number to an entire 18-car frame. V206 resolves each
car's fuel mass against that car's own lap in the V86 physics ledger.
Force limits, dry mass, aerodynamics, commands and the common time grid remain
explicit inputs. No V40/V41 field is converted into force.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence
from f1_integrated_race_engine_v86 import RaceCarV86, RaceConfigV86, RaceResultV86, simulate_integrated_race_v86
from f1_v86_force_balance_v168 import VehicleForceParametersV168, VehicleForceCommandV168, VehicleForceStateV168

@dataclass(frozen=True)
class ForceInputFrameV206:
    timestamp_s: float
    lap_by_car: Mapping[str, int]
    commands: Mapping[str, VehicleForceCommandV168]

@dataclass(frozen=True)
class ForceBalanceFrameV206:
    timestamp_s: float
    lap_by_car: Mapping[str, int]
    vehicles: Mapping[str, VehicleForceStateV168]

@dataclass(frozen=True)
class V86PerCarLapForceResultV206:
    race_result: RaceResultV86
    frames: tuple[ForceBalanceFrameV206, ...]
    car_ids: tuple[str, ...]
    circuit_length_m: float
    dt_s: float
    coupling_status: str
    force_parameter_provenance: str
    motion_provenance: str

def simulate_v86_per_car_lap_force_balance_v206(
    cars: Sequence[RaceCarV86], config: RaceConfigV86,
    parameters: Sequence[VehicleForceParametersV168],
    inputs: Sequence[ForceInputFrameV206], *, dt_s: float,
    air_density_kg_m3: float = 1.225, gravity_mps2: float = 9.80665,
    force_parameter_provenance: str = "EXTERNAL_ASSUMPTION",
    motion_provenance: str = "EXPLICIT_PER_CAR_LAP_COMMANDS",
) -> V86PerCarLapForceResultV206:
    """Integrate V168's force balance using a distinct V86 lap per car/frame."""
    ids = {car.car_id for car in cars}
    if len(cars) != 18 or len(ids) != 18:
        raise ValueError("V206 requires exactly 18 unique V86 cars")
    params = {item.car_id: item for item in parameters}
    if len(params) != 18 or set(params) != ids:
        raise ValueError("V206 force parameters must cover exactly the V86 car IDs")
    for item in params.values():
        item.validate()
    if not isfinite(dt_s) or not 0 < dt_s <= 0.25:
        raise ValueError("V206 timestep must be in (0, 0.25]")
    if (not isfinite(air_density_kg_m3) or air_density_kg_m3 <= 0
            or not isfinite(gravity_mps2) or gravity_mps2 <= 0):
        raise ValueError("V206 air density and gravity must be positive finite values")
    if not inputs:
        raise ValueError("V206 requires explicit time-stamped force frames")

    race = simulate_integrated_race_v86(cars, config)
    fuel = {(row.car_id, row.lap): row.fuel_before_kg for row in race.physics_ledger}
    previous_time = None
    previous_laps: dict[str, int] = {}
    for frame in inputs:
        if not isfinite(frame.timestamp_s) or (previous_time is not None and frame.timestamp_s <= previous_time):
            raise ValueError("V206 timestamps must be finite and strictly increasing")
        if set(frame.lap_by_car) != ids:
            raise ValueError("Every V206 frame must assign a lap to the exact 18 car IDs")
        if set(frame.commands) != ids:
            raise ValueError("Every V206 frame must contain commands for the exact 18 car IDs")
        for car_id in ids:
            lap = frame.lap_by_car[car_id]
            if isinstance(lap, bool) or not isinstance(lap, int) or not 1 <= lap <= config.race_laps:
                raise ValueError("V206 per-car lap must be an integer within the V86 race")
            if car_id in previous_laps and lap < previous_laps[car_id]:
                raise ValueError("V206 per-car lap assignments must never move backwards")
            if (car_id, lap) not in fuel:
                raise ValueError(f"V206 has no V86 fuel ledger row for {car_id} lap {lap}")
            command = frame.commands[car_id]
            if not all(isfinite(x) for x in (command.throttle_pct, command.brake_pct, command.road_grade)):
                raise ValueError("V206 commands must be finite")
            if (not 0 <= command.throttle_pct <= 100 or not 0 <= command.brake_pct <= 100
                    or abs(command.road_grade) > 0.25):
                raise ValueError("V206 pedal command or road grade outside supported range")
            if command.throttle_pct > 0 and command.brake_pct > 0:
                raise ValueError("V206 does not allow simultaneous throttle and brake")
        if previous_time is not None and abs((frame.timestamp_s - previous_time) - dt_s) > 1e-6:
            raise ValueError("V206 frame spacing must match the declared timestep")
        previous_time = frame.timestamp_s
        previous_laps = dict(frame.lap_by_car)

    states = {car_id: {"distance": 0.0, "speed": 0.0} for car_id in ids}
    outputs = []
    for index, frame in enumerate(inputs):
        step = 0.0 if index == 0 else frame.timestamp_s - inputs[index - 1].timestamp_s
        vehicles = {}
        for car_id, command in frame.commands.items():
            p, st = params[car_id], states[car_id]
            lap = frame.lap_by_car[car_id]
            fuel_mass = fuel[(car_id, lap)]
            mass, speed = p.dry_mass_kg + fuel_mass, st["speed"]
            drive = p.max_drive_force_n * command.throttle_pct / 100.0
            brake = p.max_brake_force_n * command.brake_pct / 100.0
            drag = 0.5 * air_density_kg_m3 * p.drag_area_m2 * speed * speed
            rolling = p.rolling_resistance_coefficient * mass * gravity_mps2
            grade = mass * gravity_mps2 * command.road_grade
            net = drive - brake - drag - rolling - grade
            if speed <= 0 and net < 0:
                acceleration, next_speed = 0.0, 0.0
            else:
                acceleration = net / mass
                next_speed = max(0.0, speed + acceleration * step)
            st["distance"] += (speed + next_speed) * 0.5 * step
            st["speed"] = next_speed
            vehicles[car_id] = VehicleForceStateV168(
                car_id, round(st["distance"], 5), round(next_speed, 6), round(acceleration, 6),
                round(drive, 3), round(brake, 3), round(drag, 3), round(rolling, 3),
                round(grade, 3), round(fuel_mass, 6), command.throttle_pct, command.brake_pct,
            )
        outputs.append(ForceBalanceFrameV206(frame.timestamp_s, dict(frame.lap_by_car), vehicles))

    return V86PerCarLapForceResultV206(
        race, tuple(outputs), tuple(sorted(ids)), config.circuit.lap_distance_km * 1000.0,
        dt_s, "V86_FUEL_MASS_LINKED_PER_CAR_PER_LAP; DRIVE_BRAKE_AND_RESISTANCE_PARAMETERS_EXTERNAL",
        force_parameter_provenance, motion_provenance,
    )

__all__ = ["ForceInputFrameV206", "ForceBalanceFrameV206", "V86PerCarLapForceResultV206",
           "simulate_v86_per_car_lap_force_balance_v206"]
