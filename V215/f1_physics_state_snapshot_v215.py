"""V215 — deep-copyable V91 tyre/fuel/engine continuation snapshots.

The snapshot is a value boundary between consecutive V91 simulation segments.
It stores the actual mutable V40/V41 state objects by deep copy; it does not
reconstruct tyre or engine state from lap-time summaries.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from math import isfinite
from typing import Sequence, Tuple

from f1_engine_reliability_v41 import EngineState
from f1_race_physics_v40 import TyreState

SLICK_COMPOUNDS = ("Soft", "Medium", "Hard")


@dataclass(frozen=True)
class RacePhysicsSnapshotV215:
    car_id: str
    tyre_state: TyreState
    engine_state: EngineState
    fuel_kg: float
    elapsed_s: float
    last_lap_s: float
    stops: int
    last_mode: str
    lap_completion_times: Tuple[float, ...]
    compounds_used: Tuple[str, ...]
    schema: str = "V215"
    race_elapsed_s: float = 0.0


def validate_snapshot_v215(snapshot: RacePhysicsSnapshotV215, expected_car_id: str | None = None) -> None:
    if not isinstance(snapshot, RacePhysicsSnapshotV215) or snapshot.schema != "V215":
        raise ValueError("V215 requires a supported physics snapshot")
    if not snapshot.car_id.strip() or (expected_car_id is not None and snapshot.car_id != expected_car_id):
        raise ValueError("V215 snapshot car ID does not match the receiving car")
    if not isinstance(snapshot.tyre_state, TyreState) or snapshot.tyre_state.compound not in SLICK_COMPOUNDS:
        raise ValueError("V215 snapshot requires a valid dry slick tyre state")
    tyre_wear = getattr(snapshot.tyre_state, "wear", None)
    tyre_temp = getattr(snapshot.tyre_state, "temperature_c", None)
    if tyre_wear is None or not isfinite(float(tyre_wear)) or float(tyre_wear) < 0:
        raise ValueError("V215 snapshot tyre wear must be finite and non-negative")
    if tyre_temp is not None and not isfinite(float(tyre_temp)):
        raise ValueError("V215 snapshot tyre temperature must be finite when present")
    if not isinstance(snapshot.engine_state, EngineState):
        raise ValueError("V215 snapshot requires the V41 engine state")
    snapshot.engine_state.validate()
    for name, value in (("fuel", snapshot.fuel_kg), ("elapsed time", snapshot.elapsed_s),
                        ("race elapsed time", snapshot.race_elapsed_s),
                        ("last lap", snapshot.last_lap_s)):
        if isinstance(value, bool) or not isfinite(float(value)) or float(value) < 0:
            raise ValueError(f"V215 snapshot {name} must be finite and non-negative")
    if not isinstance(snapshot.stops, int) or isinstance(snapshot.stops, bool) or snapshot.stops < 0:
        raise ValueError("V215 snapshot stop count must be a non-negative integer")
    if not isinstance(snapshot.last_mode, str) or not snapshot.last_mode:
        raise ValueError("V215 snapshot requires the last driving mode")
    if float(snapshot.race_elapsed_s) > float(snapshot.elapsed_s) + 1e-8:
        raise ValueError("V215 race clock cannot exceed the cumulative physical clock")
    previous = 0.0
    for crossing in snapshot.lap_completion_times:
        if isinstance(crossing, bool) or not isfinite(float(crossing)) or float(crossing) <= previous:
            raise ValueError("V215 lap completion times must be finite and strictly increasing")
        previous = float(crossing)
    if previous > float(snapshot.race_elapsed_s) + 1e-8:
        raise ValueError("V215 lap completion cannot occur after the official race clock")
    if not snapshot.compounds_used or any(c not in SLICK_COMPOUNDS for c in snapshot.compounds_used):
        raise ValueError("V215 snapshot must preserve the slick compounds already used")
    if snapshot.tyre_state.compound not in snapshot.compounds_used:
        raise ValueError("V215 current tyre compound must be present in compounds used")


def create_snapshot_v215(
    *, car_id: str, tyre_state: TyreState, engine_state: EngineState,
    fuel_kg: float, elapsed_s: float, last_lap_s: float, stops: int,
    last_mode: str, lap_completion_times: Sequence[float], compounds_used: Sequence[str],
    race_elapsed_s: float | None = None,
) -> RacePhysicsSnapshotV215:
    snapshot = RacePhysicsSnapshotV215(
        car_id=car_id,
        tyre_state=deepcopy(tyre_state),
        engine_state=deepcopy(engine_state),
        fuel_kg=float(fuel_kg),
        elapsed_s=float(elapsed_s),
        last_lap_s=float(last_lap_s),
        stops=stops,
        last_mode=last_mode,
        lap_completion_times=tuple(float(x) for x in lap_completion_times),
        compounds_used=tuple(sorted(set(compounds_used))),
        race_elapsed_s=float(elapsed_s if race_elapsed_s is None else race_elapsed_s),
    )
    validate_snapshot_v215(snapshot, car_id)
    return snapshot


def clone_snapshot_v215(snapshot: RacePhysicsSnapshotV215) -> RacePhysicsSnapshotV215:
    validate_snapshot_v215(snapshot)
    cloned = deepcopy(snapshot)
    validate_snapshot_v215(cloned, snapshot.car_id)
    return cloned


__all__ = [
    "RacePhysicsSnapshotV215",
    "validate_snapshot_v215",
    "create_snapshot_v215",
    "clone_snapshot_v215",
]
