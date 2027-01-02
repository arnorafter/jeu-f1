"""V386 — composition of V385 physical overtakes with archived V52/V54/V44 engines.

The historical engines are loaded unchanged from the repository's V57 research
archive through zipimport. V55 invokes V52 and V54; V44 contributes only its
separate graining loss, never ordinary wear or thermal loss already represented
by V52. No frozen coefficient or sporting rule is altered.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass, replace
from pathlib import Path
import sys
from typing import Any, Mapping, Sequence

from V377.lateral_motion_v377 import LateralMotionRunV377
from V385.overtake_scenario_runner_v385 import (
    OvertakeScenarioRunV385, run_overtake_scenario_v385,
)
from V395.track_aware_overtake_v395 import (
    TrackAwareOvertakeRunV395, run_track_aware_overtake_v395,
)


@dataclass(frozen=True)
class IntegratedRaceRunV386:
    physical_run: OvertakeScenarioRunV385
    race_result: Any
    tyre_results_by_car: Mapping[str, Any]
    graining_loss_s_by_car: Mapping[str, float]
    graining_adjusted_standings: tuple[Any, ...]
    duel_opportunity_enabled: bool
    track_aware_run: TrackAwareOvertakeRunV395 | None = None
    provenance: str = "V385_V395_PLUS_ARCHIVED_V55_V52_V54_AND_V44"


def load_validated_engines_v386() -> Mapping[str, Any]:
    """Load the original archived modules without copying or rewriting them."""
    archive = Path(__file__).resolve().parents[1] / "F1_Race_Physics_V57_research_package.zip"
    if not archive.is_file():
        raise FileNotFoundError(f"V386 legacy engine archive missing: {archive}")
    zip_root = f"{archive}/F1_V52_work"
    if zip_root not in sys.path:
        sys.path.insert(0, zip_root)
    import f1_driver_ai_v51 as v51
    import f1_race_field_ai_v52 as v52
    import f1_duel_engine_v54 as v54
    import f1_duel_race_control_v55 as v55
    import f1_tyre_lifecycle_v44 as v44
    return {"V51": v51, "V52": v52, "V54": v54, "V55": v55, "V44": v44}


def _extract_standings(result: Any) -> tuple[Any, ...]:
    """Find the V55 standings collection without assuming its wrapper name."""
    seen: set[int] = set()
    def walk(value: Any, depth: int = 0):
        if depth > 4 or id(value) in seen:
            return None
        seen.add(id(value))
        if isinstance(value, (tuple, list)) and value and all(
            hasattr(row, "car_id") and hasattr(row, "elapsed_s")
            and hasattr(row, "last_lap_s") for row in value
        ):
            return tuple(value)
        if is_dataclass(value):
            for f in fields(value):
                found = walk(getattr(value, f.name), depth + 1)
                if found is not None:
                    return found
        elif isinstance(value, Mapping):
            for item in value.values():
                found = walk(item, depth + 1)
                if found is not None:
                    return found
        return None
    return walk(result) or ()


def _adjust_standings_for_graining(
    standings: Sequence[Any], losses: Mapping[str, float], *,
    event_lap: int, from_event_lap: bool = False,
) -> tuple[Any, ...]:
    """Apply V44 graining at the event lap and rebuild positions per lap."""
    adjusted = []
    for row in standings:
        row_lap = int(getattr(row, "lap", event_lap))
        applies = not from_event_lap or row_lap >= event_lap
        loss = float(losses.get(str(row.car_id), 0.0)) if applies else 0.0
        changes = {"elapsed_s": float(row.elapsed_s) + loss}
        if row_lap == event_lap and hasattr(row, "last_lap_s"):
            changes["last_lap_s"] = float(row.last_lap_s) + loss
        allowed = {f.name for f in fields(row)} if is_dataclass(row) else set()
        changes = {k: v for k, v in changes.items() if k in allowed}
        adjusted.append(replace(row, **changes) if changes else row)

    has_lap = bool(adjusted) and hasattr(adjusted[0], "lap")
    groups: dict[Any, list[Any]] = {}
    for row in adjusted:
        groups.setdefault(getattr(row, "lap", None), []).append(row)
    result = []
    for lap_rows in groups.values():
        lap_rows.sort(key=lambda row: float(row.elapsed_s))
        leader = float(lap_rows[0].elapsed_s)
        for index, row in enumerate(lap_rows, start=1):
            changes = {}
            names = {f.name for f in fields(row)} if is_dataclass(row) else set()
            if "position" in names:
                changes["position"] = index
            if "gap_to_leader_s" in names:
                changes["gap_to_leader_s"] = float(row.elapsed_s) - leader
            result.append(replace(row, **changes) if changes else row)
    if has_lap:
        result.sort(key=lambda row: (int(row.lap), int(row.position)))
    else:
        result.sort(key=lambda row: int(row.position))
    return tuple(result)


def run_integrated_overtake_v386(
    source_run: LateralMotionRunV377,
    *,
    scenario_id: str,
    attacker_id: str,
    defender_id: str,
    max_lateral_speed_mps_by_car: Mapping[str, float],
    max_lateral_accel_mps2_by_car: Mapping[str, float],
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
    cars: Sequence[Any],
    race_config: Any,
    opportunity: Mapping[str, Any],
    tyre_inputs_by_car: Mapping[str, Mapping[str, Any]],
    duel_tuning: Any = None,
    tyre_config: Any = None,
    circuit_name: str | None = None,
    vehicle_length_m_by_car: Mapping[str, float] | None = None,
    vehicle_width_m_by_car: Mapping[str, float] | None = None,
) -> IntegratedRaceRunV386:
    """Run physical validation first, then V55(V52+V54), and V44 graining.

    opportunity must contain the original V55 external event fields:
    lap, window_id, opportunity_strength, max_gap_s and relative_gap_gain_s.
    Those event values remain supplied by the caller; V386 does not estimate
    a pass window or a time gain. Each tyre input contains tyre_set,
    lap_input and seed.
    """
    engines = load_validated_engines_v386()
    car_ids = [str(car.car_id) for car in cars]
    if len(car_ids) != 18 or len(set(car_ids)) != 18:
        raise ValueError("V386 requires exactly 18 cars with unique identifiers")
    if set(tyre_inputs_by_car) != set(car_ids):
        raise ValueError("V386 requires one V44 tyre input for each of the 18 cars")
    track_aware = None
    if circuit_name is not None:
        if vehicle_length_m_by_car is None or vehicle_width_m_by_car is None:
            raise ValueError("V386 track-aware duels require vehicle length and width for all cars")
        expected_ids = set(car_ids)
        if set(vehicle_length_m_by_car) != expected_ids or set(vehicle_width_m_by_car) != expected_ids:
            raise ValueError("V386 vehicle dimensions must cover exactly the 18 race cars")
        track_aware = run_track_aware_overtake_v395(
            source_run, circuit_name=circuit_name, scenario_id=scenario_id,
            attacker_id=attacker_id, defender_id=defender_id,
            max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
            max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
            vehicle_length_m_by_car=vehicle_length_m_by_car,
            vehicle_width_m_by_car=vehicle_width_m_by_car,
            envelope_radius_m=envelope_radius_m,
            initial_attacker_deficit_m=initial_attacker_deficit_m,
            maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
            required_exit_lead_m=required_exit_lead_m,
        )
        physical = track_aware.scenario_run
        geometry_accepted = track_aware.duel_resolved
    else:
        physical = run_overtake_scenario_v385(
            source_run, scenario_id=scenario_id,
            attacker_id=attacker_id, defender_id=defender_id,
            max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
            max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
            envelope_radius_m=envelope_radius_m,
            initial_attacker_deficit_m=initial_attacker_deficit_m,
            maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
            required_exit_lead_m=required_exit_lead_m,
        )
        geometry_accepted = physical.accepted

    tyre_results: dict[str, Any] = {}
    graining_losses: dict[str, float] = {}
    effective_tyre_config = tyre_config or engines["V44"].TyreModelConfig()
    for car_id, item in tyre_inputs_by_car.items():
        required = {"tyre_set", "lap_input", "seed", "lap"}
        missing = required - set(item)
        if missing:
            raise ValueError(f"V386 tyre input for {car_id} missing: {sorted(missing)}")
        result = engines["V44"].advance_tyre_set(
            item["tyre_set"], lap=item["lap_input"], seed=item["seed"], config=effective_tyre_config
        )
        tyre_results[str(car_id)] = result
        # V52 already accounts for ordinary wear/thermal/cliff pace costs.
        # Only V44's separate graining component is added to avoid double count.
        graining_losses[str(car_id)] = float(result.graining_loss_s)

    v55 = engines["V55"]
    event = None
    enabled = bool(geometry_accepted if track_aware is not None else physical.accepted)
    if enabled:
        event_data = dict(opportunity)
        event_data.update({
            "attacker_car_id": attacker_id,
            "defender_car_id": defender_id,
            "source": event_data.get("source", "V386_physical_gate"),
        })
        event = v55.DuelOpportunityV55(**event_data)
    opportunities = [event] if event is not None else []
    if duel_tuning is None:
        race_result = v55.simulate_race_with_duels_v55(
            cars, race_config, opportunities
        )
    else:
        race_result = v55.simulate_race_with_duels_v55(
            cars, race_config, opportunities, tuning=duel_tuning
        )
    event_laps = {int(item["lap"]) for item in tyre_inputs_by_car.values()}
    if len(event_laps) != 1:
        raise ValueError("V386 requires one shared tyre event lap for all supplied cars")
    event_lap = next(iter(event_laps))
    if not hasattr(race_result, "final_standings") or not hasattr(race_result, "lap_standings"):
        raise TypeError("V386 expected the original V55 RaceResultV55 contract")
    final_standings = _adjust_standings_for_graining(
        race_result.final_standings, graining_losses, event_lap=event_lap
    )
    lap_standings = _adjust_standings_for_graining(
        race_result.lap_standings, graining_losses, event_lap=event_lap,
        from_event_lap=True,
    )
    race_result = replace(
        race_result, final_standings=final_standings,
        lap_standings=lap_standings,
    )
    return IntegratedRaceRunV386(
        physical, race_result, tyre_results, graining_losses,
        final_standings, enabled, track_aware,
    )


__all__ = [
    "IntegratedRaceRunV386", "load_validated_engines_v386",
    "run_integrated_overtake_v386",
]
