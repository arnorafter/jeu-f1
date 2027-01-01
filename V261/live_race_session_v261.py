"""V261 — in-memory interactive single-GP session on the validated V101 engine.

A worker runs the real 18-car V101 simulation. At each lap boundary it publishes
only completed-lap observations, briefly accepts player commands, and resumes
automatically. No sample standings or hidden setup/weather data are fabricated.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from threading import Event, RLock, Thread
from typing import Any, Mapping
from uuid import uuid4

from V92.f1_vehicle_potential_v92 import prepare_grid_v92
from f1_event_driven_race_engine_v101 import ENGINE_MODES, SLICK_COMPOUNDS
from V373.incident_enabled_race_engine_v373 import (
    simulate_incident_enabled_race_v373 as simulate_event_driven_race_v101,
)
from V298.live_race_weather_v298 import observe_live_weather_v298, prepare_live_weather_v298
from V315.live_rain_config_v315 import prepare_live_rain_config_v315
from V187.f1_starting_grid_v187 import build_starting_grid_v187
from V258.live_grand_prix_interaction_v258 import (
    RaceSignalV258, answer_engineer_question_v258, select_next_flash_v258,
)
from V458.live_duel_audit_feed_v458 import normalize_duel_audits_v458
from V459.live_physical_duel_runtime_v459 import generate_live_physical_duel_audits_v459
from V460.simple_race_rules_v460 import summarize_race_rules_v460
from V462.duel_result_signal_adapter_v462 import duel_results_to_signals_v462
from V464.live_duel_telemetry_ingress_v464 import LiveDuelTelemetryIngressV464
from V465.live_duel_presence_ingress_v465 import LiveDuelPresenceIngressV465
from V466.explicit_lateral_handoff_v466 import forward_explicit_lateral_snapshot_v466
from V155.f1_geometric_duel_resolution_v155 import DriverDuelContextV155, PassingWindowGeometryV155
from V373.incident_policy_v373 import (
    CarIncidentContextV373, IncidentKindV373, PenaltyKindV373, PenaltyStateV373,
    RaceFlagV373, apply_penalty_v373, advance_penalty_v373,
    decide_race_control_v373, generate_incidents_v373,
)


def _standing(row: Any) -> dict[str, Any]:
    return {
        "lap": row.lap, "completed_laps": row.completed_laps,
        "progress_laps": row.progress_laps, "position": row.position,
        "car_id": row.car_id, "driver": row.driver, "team": row.team,
        "elapsed_s": row.elapsed_s, "gap_to_leader_s": row.gap_to_leader_s,
        "last_lap_s": row.last_lap_s,
        "rubber_remaining_percent": row.rubber_remaining_percent,
        "compound": row.compound, "fuel_remaining_kg": row.fuel_remaining_kg,
        "pit_stops": row.pit_stops, "engine_health": row.engine_health,
        "last_driving_mode": row.last_driving_mode,
        "status": getattr(row, "status", "RUNNING"),
        "retirement_reason": getattr(row, "retirement_reason", None),
    }


def _ledger(row: Any) -> dict[str, Any]:
    return {
        "lap": row.lap, "car_id": row.car_id, "driver": row.driver,
        "compound": row.compound, "fuel_before_kg": row.fuel_before_kg,
        "fuel_after_kg": row.fuel_after_kg,
        "tyre_wear_before": row.tyre_wear_before,
        "tyre_wear_after": row.tyre_wear_after,
        "tyre_temperature_after_c": row.tyre_temperature_after_c,
        "safety_car": row.safety_car, "warnings": list(row.warnings),
    }


@dataclass
class _Session:
    session_id: str
    gp: str
    player_driver: str
    player_car_id: str
    race_laps: int
    tick_seconds: float
    weather_report: Mapping[str, Any]
    driver_chronometry: Mapping[str, Any] = field(default_factory=dict)
    circuit_affinity: Mapping[str, Any] = field(default_factory=dict)
    status: str = "starting"
    current_lap: int = 0
    waiting: bool = False
    snapshot: dict[str, Any] = field(default_factory=dict)
    commands: dict[int, dict[str, Any]] = field(default_factory=dict)
    shown_event_ids: set[str] = field(default_factory=set)
    previous_standings: tuple[Any, ...] = ()
    previous_sc_active: bool = False
    incident_history: list[dict[str, Any]] = field(default_factory=list)
    steward_history: list[dict[str, Any]] = field(default_factory=list)
    pending_investigations: dict[str, dict[str, Any]] = field(default_factory=dict)
    penalty_history: list[dict[str, Any]] = field(default_factory=list)
    race_control_history: list[dict[str, Any]] = field(default_factory=list)
    pending_flash_events: list[dict[str, Any]] = field(default_factory=list)
    segmented_progress_snapshots: list[dict[str, Any]] = field(default_factory=list)
    duel_presence_history: list[dict[str, Any]] = field(default_factory=list)
    duel_presence_ingress: Any = None
    penalty_states: dict[str, PenaltyStateV373] = field(default_factory=dict)
    race_time_adjustments: dict[str, float] = field(default_factory=dict)
    retired_cars: dict[str, str] = field(default_factory=dict)
    damage_repair_pending: set[str] = field(default_factory=set)
    disqualified_cars: set[str] = field(default_factory=set)
    safety_car_until_lap: int = 0
    red_flag_until_lap: int = 0
    red_flag_restart_laps: set[int] = field(default_factory=set)
    red_flag_restart_consumed: set[int] = field(default_factory=set)
    applied_incident_effect_laps: set[int] = field(default_factory=set)
    pending_penalty_service_by_lap: dict[int, dict[str, float]] = field(default_factory=dict)
    finish_extension_used: bool = False
    current_race_control: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    final_classification: list[dict[str, Any]] = field(default_factory=list)
    lock: RLock = field(default_factory=RLock)
    wake: Event = field(default_factory=Event)
    thread: Thread | None = None


_SESSIONS: dict[str, _Session] = {}
_SESSIONS_LOCK = RLock()
_ACTIVE_SESSION: str | None = None


def _adjust_live_standings_v373(
    session: _Session, rows: list[dict[str, Any]], *, finished: bool = False
) -> list[dict[str, Any]]:
    """Apply stewarding time adjustments and official DNF/DSQ status to the live order."""
    adjusted = []
    for source in rows:
        row = dict(source)
        car_id = row["car_id"]
        row["race_time_adjustment_s"] = round(session.race_time_adjustments.get(car_id, 0.0), 3)
        row["elapsed_s"] = round(float(row["elapsed_s"]) + row["race_time_adjustment_s"], 3)
        if car_id in session.disqualified_cars:
            row["status"] = "DISQUALIFIED"
        elif car_id in session.retired_cars:
            row["status"] = "RETIRED"
            row["retirement_reason"] = session.retired_cars[car_id]
        else:
            row["status"] = "FINISHED" if finished else row.get("status", "RUNNING")
        adjusted.append(row)
    adjusted.sort(key=lambda row: (
        2 if row["status"] == "DISQUALIFIED" else
        1 if row["status"] == "RETIRED" else 0,
        -int(row.get("completed_laps", 0)),
        float(row["elapsed_s"]),
        row["car_id"],
    ))
    active_times = [row["elapsed_s"] for row in adjusted if row["status"] not in ("RETIRED", "DISQUALIFIED")]
    leader_time = min(active_times) if active_times else 0.0
    for position, row in enumerate(adjusted, 1):
        row["position"] = position
        row["gap_to_leader_s"] = round(max(0.0, row["elapsed_s"] - leader_time), 3)
    return adjusted


def _penalty_rows_v373(session: _Session, driver_by_car: Mapping[str, str]) -> list[dict[str, Any]]:
    rows = []
    for car_id, state in sorted(session.penalty_states.items()):
        if state.warning_count or state.pending_time_penalty_s or state.pending_drive_through or state.pending_stop_go or state.disqualified:
            rows.append({
                "car_id": car_id,
                "driver": driver_by_car.get(car_id, car_id),
                "warnings": state.warning_count,
                "pending_time_penalty_s": round(state.pending_time_penalty_s, 3),
                "drive_through_pending": state.pending_drive_through,
                "stop_go_pending": state.pending_stop_go,
                "green_laps_remaining": state.remaining_green_laps,
                "disqualified": state.disqualified or car_id in session.disqualified_cars,
            })
    return rows


def _build_live_state(session: _Session, lap: int, standings, ledger, pits, config) -> dict[str, Any]:
    # The physical engine may hold the finish under Safety Car beyond the
    # initial three-lap restart extension. Extend weather only as the live
    # session actually reaches those laps, carrying forward the last known row.
    timeline = session.weather_report.get("timeline")
    if isinstance(timeline, list) and timeline and lap > len(timeline):
        last_weather = dict(timeline[-1])
        for extra_lap in range(len(timeline) + 1, lap + 1):
            timeline.append({**last_weather, "lap": extra_lap})
        session.weather_report["timeline_extension"] = {
            "method": "HOLD_LAST_GENERATED_CONDITIONS",
            "source_lap": last_weather.get("lap"),
            "added_laps": len(timeline) - int(last_weather.get("lap", len(timeline))),
        }
    rows = sorted(standings, key=lambda row: row.position)
    driver_by_car = {row.car_id: row.profile.driver for row in getattr(session, "race_cars", ())}
    rain_physics = session.weather_report.get("live_rain_physics", {})
    rain_physics_active_this_lap = (
        bool(rain_physics.get("physics_applied"))
        and lap in rain_physics.get("rain_laps", ())
    )
    own = next((row for row in rows if row.car_id == session.player_car_id), None)
    if own is None:
        weather = observe_live_weather_v298(session.weather_report, lap)
        weather = {**weather,
                   "physics_applied": rain_physics_active_this_lap,
                   "wet_tyre_physics_enabled": bool(session.weather_report.get("wet_race_enabled"))}
        return {
            "lap": max(0, lap - 1), "standings": [], "engineer_state": {
                "weather_now": dict(weather), "track_condition": weather["condition"],
                "rain_observed": weather["rainfall"],
            },
            "weather": weather,
            "weather_physics_applied": rain_physics_active_this_lap,
            "wet_race_enabled": bool(session.weather_report.get("wet_race_enabled")),
            "future_information_used": False,
            "hidden_optima_accessed": False, "next_flash": None,
            "waiting_for_player": False,
        }
    player_ledger = next((row for row in ledger if row.car_id == session.player_car_id and row.lap == lap - 1), None)
    pit_ids = {event.car_id for event in pits}
    signals: list[RaceSignalV258] = []
    sc_now = any(row.safety_car for row in ledger)
    weather = observe_live_weather_v298(session.weather_report, lap)
    weather = {**weather,
               "physics_applied": rain_physics_active_this_lap,
               "wet_tyre_physics_enabled": bool(session.weather_report.get("wet_race_enabled"))}
    if sc_now != session.previous_sc_active:
        status = "déployée" if sc_now else "rentrée"
        signals.append(RaceSignalV258(
            f"safety-car-{status}-tour-{lap-1}", lap-1, "SAFETY_CAR",
            f"Safety Car {status}.", 100, True,
            {"active": sc_now, "lap": lap-1},
        ))
    for event in pits:
        if event.car_id != session.player_car_id:
            signals.append(RaceSignalV258(
                f"rival-pit-{event.car_id}-lap-{lap-1}", lap-1, "RIVAL_PIT_STOP",
                f"{event.driver} rentre aux stands.", 65, False,
                {"driver": event.driver, "team": event.team,
                 "compound_fitted": event.compound_fitted},
            ))
    # A position change alone is not proof of an on-track pass: it can result
    # from lapping, retirements, penalties or timing classification. Confirmed
    # duel signals must arrive from the explicit V155/V462 geometric pipeline.
    flash = select_next_flash_v258(signals, max(1, lap-1), session.shown_event_ids)
    if flash is not None:
        session.shown_event_ids.add(flash.event_id)
    race_flash = next(
        (item for item in session.pending_flash_events
         if item["event_id"] not in session.shown_event_ids),
        None,
    )
    if race_flash is not None:
        session.shown_event_ids.add(race_flash["event_id"])
    rivals = [{
        "driver": row.driver, "team": row.team, "position": row.position,
        "gap_to_leader_s": row.gap_to_leader_s,
        "gap_to_player_s": round(row.elapsed_s-own.elapsed_s, 3),
        "last_lap_s": row.last_lap_s, "compound": row.compound,
        "rubber_remaining_percent": row.rubber_remaining_percent,
        "pit_stops": row.pit_stops,
    } for row in rows if row.car_id != session.player_car_id]
    state: dict[str, Any] = {
        "rivals": rivals,
        "weather_now": dict(weather),
        "track_condition": weather["condition"],
        "rain_observed": weather["rainfall"],
        "positions": {row.driver: row.position for row in rows},
        "gaps": {row.driver: round(row.elapsed_s-own.elapsed_s, 3)
                 for row in rows if row.car_id != session.player_car_id},
        "recent_lap_times": {row.driver: row.last_lap_s for row in rows},
        "tyre_states": {"compound": own.compound,
                        "rubber_remaining_percent": own.rubber_remaining_percent,
                        "pit_stops": own.pit_stops},
        "wear_percent": {"rubber_remaining": own.rubber_remaining_percent},
        "current_strategy": {"compound": own.compound,
                             "pit_stops_completed": own.pit_stops},
        "available_compounds": list(SLICK_COMPOUNDS),
        "pit_lane_loss_s": config.pit_lane_loss_s,
        "stint_history": [{
            "lap": event.lap, "compound_before": event.compound_before,
            "compound_fitted": event.compound_fitted, "total_loss_s": event.total_loss_s,
        } for event in pits if event.car_id == session.player_car_id],
        "rival_pit_stops": [{
            "lap": event.lap, "driver": event.driver, "team": event.team,
            "compound_fitted": event.compound_fitted,
        } for event in pits if event.car_id != session.player_car_id],
    }
    if player_ledger is not None:
        state["tyre_temperatures_c"] = {"player": player_ledger.tyre_temperature_after_c}
    session.previous_sc_active = sc_now
    session.previous_standings = tuple(rows)
    return {
        "lap": lap-1, "race_laps": session.race_laps,
        "standings": _adjust_live_standings_v373(session, [_standing(row) for row in rows]),
        "player": next(
            row for row in _adjust_live_standings_v373(session, [_standing(item) for item in rows])
            if row["car_id"] == session.player_car_id
        ),
        "player_physics": _ledger(player_ledger) if player_ledger else None,
        "engineer_state": state,
        "next_flash": (
            dict(race_flash) if race_flash is not None else
            (None if flash is None else {
                "event_id": flash.event_id, "kind": flash.kind,
                "message": flash.message, "requires_decision": flash.requires_decision,
                "facts": dict(flash.facts),
            })
        ),
        "duel_presence": {
            "source": "V465_V92_18_CIRCUIT_WINDOWS",
            "recent_events": [dict(item) for item in session.duel_presence_history[-10:]],
            "last_detection": dict(session.snapshot.get("duel_presence", {})),
            "success_decided": False,
        },
        "race_control": dict(session.current_race_control) if session.current_race_control else {
            "flag": RaceFlagV373.GREEN.value, "safety_car_active": False,
            "red_flag_active": False, "reason": "Piste dégagée.",
        },
        "incident_history": list(session.incident_history),
        "steward_history": list(session.steward_history),
        "pending_investigations": list(session.pending_investigations.values()),
        "penalty_history": list(session.penalty_history),
        "race_control_history": list(session.race_control_history),
        "penalties": _penalty_rows_v373(session, driver_by_car),
        "future_information_used": False, "hidden_optima_accessed": False,
        "wheel_track_audit": dict(getattr(session, "current_wheel_audit", {
            "status": "NO_ACTIVE_DUEL",
            "duels_checked": 0,
            "wheel_rule": "ONE_WHEEL_OUT_TOLERATED_TWO_OR_MORE_VIOLATION",
            "results": [],
            "source": "V451_V448_TIMESTAMPED_PHYSICAL_AUDIT",
        })),
        "race_rules": summarize_race_rules_v460(getattr(session, "current_wheel_audit", {
            "duels_checked": 0, "results": [],
        })),
        "wet_race_enabled": bool(session.weather_report.get("wet_race_enabled")),
        "weather": weather,
        "weather_physics_applied": rain_physics_active_this_lap,
        "driver_chronometry": dict(session.driver_chronometry),
        "circuit_affinity": dict(session.circuit_affinity),
        "segmented_progress": {
            "source": "V373_SIMULATION_GENERATED_LONGITUDINAL_SEGMENTS",
            "snapshot_count": len(session.segmented_progress_snapshots),
            "latest_timestamp_s": (
                session.segmented_progress_snapshots[-1]["timestamp_s"]
                if session.segmented_progress_snapshots else None
            ),
            "latest_active_car_count": (
                len(session.segmented_progress_snapshots[-1]["cars"])
                if session.segmented_progress_snapshots else 0
            ),
            "segment_interval_s": 0.5,
            "lateral_position_available": False,
            "duel_resolution_published": False,
        },
    }


def start_live_race_v261(payload: Mapping[str, Any], gp: str, player_driver: str,
                         tick_seconds: float = 4.0) -> dict[str, Any]:
    """Start one real GP from a complete, explicitly supplied season draft."""
    global _ACTIVE_SESSION
    if not isinstance(payload, Mapping):
        raise ValueError("A complete new-game payload is required")
    if not isinstance(gp, str) or not gp.strip():
        raise ValueError("Choose one Grand Prix")
    if not isinstance(player_driver, str) or not player_driver.strip():
        raise ValueError("Choose the player's driver")
    if isinstance(tick_seconds, bool) or not isinstance(tick_seconds, (int, float)) or not 0.1 <= tick_seconds <= 15:
        raise ValueError("Race pacing must be between 0.1 and 15 seconds per lap")
    opponent_ai_summary = None
    if payload.get("opponent_ai_enabled") is True or "player_setups_by_gp" in payload:
        from V257.opponent_ai_season_binding_v257 import prepare_opponent_ai_season_v257
        plans, opponent_ai_summary = prepare_opponent_ai_season_v257(dict(payload))
    else:
        from V117.f1_season_plan_builder_v117 import build_season_plans_v117
        plans = build_season_plans_v117(dict(payload))
    plan = next((item for item in plans if item.gp == gp), None)
    if plan is None:
        raise ValueError("The selected Grand Prix is not in the official calendar")
    prepared_grid = prepare_grid_v92(plan.cars, gp)
    from V319.frozen_driver_grid_bridge_v319 import apply_frozen_driver_chronometry_to_grid_v319
    race_cars, driver_chronometry_report = apply_frozen_driver_chronometry_to_grid_v319(
        prepared_grid.cars, gp
    )
    affinity_report = {
        "version": "V316", "applied": True,
        "application": "three_equal_lap_thirds", "per_lap_effect": True,
        "driver_count": 18,
        "source": "V319 bridge using frozen V318 chronometry and V316 affinity",
        "drivers": [
            {"driver": row["driver"], "gp": gp,
             "affinity_gain_s_per_lap": row["affinity_gain_s_per_lap"],
             "gain_per_third_s": row["affinity_gain_s_per_lap"] / 3.0}
            for row in driver_chronometry_report["drivers"]
        ],
    }
    qualifying_order = payload.get("qualifying_order_car_ids")
    starting_grid_report = {"version": "V187", "applied": False,
                            "source": "NO_QUALIFYING_ORDER_SUPPLIED"}
    if qualifying_order is not None:
        if not isinstance(qualifying_order, (list, tuple)):
            raise ValueError("qualifying_order_car_ids must be an ordered list of 18 car IDs")
        expected_car_ids = tuple(car.car_id for car in race_cars)
        grid = build_starting_grid_v187(qualifying_order, expected_car_ids)
        cars_by_id = {car.car_id: car for car in race_cars}
        race_cars = tuple(cars_by_id[slot.car_id] for slot in grid.slots)
        starting_grid_report = {
            "version": "V187", "applied": True,
            "source": "QUALIFYING_CLASSIFICATION",
            "slots": [{"position": slot.position, "car_id": slot.car_id}
                      for slot in grid.slots],
        }
    chrono_report = {**driver_chronometry_report, "applied": True}
    player_car = next((car for car in race_cars if car.profile.driver == player_driver), None)
    if player_car is None:
        raise ValueError("The selected player driver is not in this race")
    weather_report = prepare_live_weather_v298(gp, plan.config.race_laps, plan.config.seed)
    race_config, rain_physics_report = prepare_live_rain_config_v315(
        plan.config, weather_report,
        rain_intensity=payload.get("live_rain_intensity"),
    )
    weather_report = {
        **weather_report,
        "physics_applied": rain_physics_report["physics_applied"],
        "wet_race_enabled": rain_physics_report["wet_race_enabled"],
        "live_rain_physics": rain_physics_report,
    }
    with _SESSIONS_LOCK:
        if _ACTIVE_SESSION is not None:
            active = _SESSIONS.get(_ACTIVE_SESSION)
            if active and active.status in ("starting", "running"):
                raise RuntimeError("A Grand Prix is already in progress on this server")
        sid = uuid4().hex
        session = _Session(sid, gp, player_driver, player_car.car_id,
                           plan.config.race_laps, float(tick_seconds), weather_report)
        session.driver_chronometry = chrono_report
        session.race_cars = tuple(race_cars)
        session.penalty_states = {car.car_id: PenaltyStateV373() for car in race_cars}
        session.race_time_adjustments = {car.car_id: 0.0 for car in race_cars}
        session.circuit_affinity = affinity_report
        session.duel_presence_ingress = LiveDuelPresenceIngressV465(
            session_id=sid,
            circuit=gp,
            circuit_length_m=float(plan.config.circuit.lap_distance_km) * 1000.0,
            car_ids=tuple(car.car_id for car in race_cars),
            publish=publish_duel_opportunities_v261,
            provenance="SIMULATION_GENERATED",
        )
        _SESSIONS[sid] = session
        _ACTIVE_SESSION = sid

    def event_context_source(lap, previous_standings, previous_ledger, previous_pits):
        """Generate current-lap incidents from completed data and decide race control."""
        if lap in session.red_flag_restart_laps and lap not in session.red_flag_restart_consumed:
            session.red_flag_restart_consumed.add(lap)
            session.current_race_control = {
                "lap": lap, "flag": RaceFlagV373.GREEN.value,
                "safety_car_active": False, "red_flag_active": False,
                "restart_procedure": "STANDING_GRID_START",
                "reason": "Reprise après drapeau rouge : départ arrêté sur la grille.",
                "incident_ids": [],
            }
            session.race_control_history.append(dict(session.current_race_control))
            session.pending_flash_events.append({
                "event_id": f"RED-FLAG-RESTART-{lap}", "kind": "RED",
                "message": "Reprise après drapeau rouge : départ arrêté sur la grille.",
                "requires_decision": False,
                "facts": dict(session.current_race_control),
            })
            return False

        # Resolve investigations only from completed evidence; obvious fault is
        # decided immediately, ordinary uncertainty gets one lap, and a red-flag
        # pile-up gets two laps at most.
        for investigation_id, pending in list(session.pending_investigations.items()):
            if lap >= int(pending["deadline_lap"]):
                decision_record = {
                    "event_id": f"{investigation_id}-FINAL-DECISION",
                    "lap": lap, "drivers": list(pending["drivers"]),
                    "action": "DECIDED", "outcome": "RACING_INCIDENT",
                    "deadline_lap": pending["deadline_lap"],
                    "reason": "Aucune faute causale établie après examen des éléments disponibles.",
                    "penalties": {}, "appeal_allowed": False,
                }
                session.steward_history.append(decision_record)
                session.pending_flash_events.append({
                    "event_id": decision_record["event_id"], "kind": "STEWARDS",
                    "message": "DIRECTION DE COURSE — INCIDENT DE COURSE — aucune pénalité.",
                    "requires_decision": False, "facts": decision_record,
                })
                session.pending_investigations.pop(investigation_id, None)

        ledger_by_car = {row.car_id: row for row in previous_ledger}
        contexts = []
        for car in race_cars:
            if car.car_id in session.retired_cars or car.car_id in session.disqualified_cars:
                # Keep the 18-car contract intact while making retired cars inert.
                contexts.append(CarIncidentContextV373(
                    car.car_id, car.profile.driver, lap, 0.0, 0.0,
                    car.crew_skill, car.pace_variation_s, 0.0, 0.0,
                ))
                continue
            prior = ledger_by_car.get(car.car_id)
            wear = float(prior.tyre_wear_after) if prior is not None else 0.0
            engine_risk = float(prior.engine_risk_index) if prior is not None else 0.0
            engine_risk = max(0.0, min(1.0, engine_risk))
            rain_by_lap = getattr(race_config, "rain_by_lap", None) or {}
            rain_default = getattr(race_config.weather, "rain_intensity", 0.0)
            rain = float(rain_by_lap.get(lap, rain_default))
            traffic_by_car_lap = getattr(race_config, "traffic_intensity_by_car_lap", None) or {}
            traffic = float(traffic_by_car_lap.get((car.car_id, lap), 0.0))
            contexts.append(CarIncidentContextV373(
                car.car_id, car.profile.driver, lap,
                max(0.0, min(1.0, wear)), engine_risk,
                car.crew_skill, car.pace_variation_s,
                max(0.0, min(1.0, rain)), max(0.0, min(1.0, traffic)),
            ))

        ordered = sorted(previous_standings, key=lambda row: (row.elapsed_s, row.car_id))
        adjacent_gaps = tuple(
            (a.car_id, b.car_id, max(0.0, float(b.elapsed_s - a.elapsed_s)))
            for a, b in zip(ordered, ordered[1:])
            if a.car_id not in session.retired_cars and b.car_id not in session.retired_cars
            and a.car_id not in session.disqualified_cars and b.car_id not in session.disqualified_cars
        )
        # Consume only timestamped physical audit records for this lap.
        # A supplied live physical input is authoritative; never silently
        # downgrade a malformed physical input to a precomputed audit.
        physical_inputs_by_lap = payload.get("physical_duel_inputs_by_lap", {}) or {}
        if not isinstance(physical_inputs_by_lap, Mapping):
            raise ValueError("physical_duel_inputs_by_lap must be a mapping")
        duel_audits_by_lap = payload.get("duel_audits_by_lap", {}) or {}
        if not isinstance(duel_audits_by_lap, Mapping):
            raise ValueError("duel_audits_by_lap must be a mapping")
        if lap in physical_inputs_by_lap:
            duel_audits = generate_live_physical_duel_audits_v459(
                session.gp, physical_inputs_by_lap[lap],
                known_car_ids=tuple(car.car_id for car in race_cars),
            )
        else:
            duel_audits = tuple(duel_audits_by_lap.get(lap, ()))
        duel_pairs, wheel_audit_summary = normalize_duel_audits_v458(
            duel_audits, known_car_ids=tuple(car.car_id for car in race_cars)
        )
        session.current_wheel_audit = {
            "lap": lap, "status": "ASSESSED" if duel_audits else "NO_ACTIVE_DUEL",
            "duels_checked": len(duel_audits),
            "wheel_rule": "ONE_WHEEL_OUT_TOLERATED_TWO_OR_MORE_VIOLATION",
            "results": list(wheel_audit_summary),
            "source": "V451_V448_TIMESTAMPED_PHYSICAL_AUDIT",
        }
        incidents = generate_incidents_v373(
            lap=lap, seed=race_config.seed, cars=tuple(contexts),
            adjacent_gaps_s=adjacent_gaps, duel_pairs=duel_pairs,
        )
        incidents = tuple(
            event for event in incidents
            if not any(car_id in session.retired_cars or car_id in session.disqualified_cars
                       for car_id in event.car_ids)
        )

        new_penalties: set[str] = set()
        driver_names = {car.car_id: car.profile.driver for car in race_cars}
        for event in incidents:
            event_payload = {
                "event_id": event.incident_id, "lap": event.lap,
                "kind": event.kind.value, "severity": event.severity.value,
                "car_ids": list(event.car_ids), "drivers": list(event.driver_names),
                "reason": event.reason, "flag": event.flag.value,
                "retired": list(event.retirement_car_ids),
                "responsible_car_ids": list(event.responsible_car_ids),
                "time_loss_by_car_s": dict(event.time_loss_by_car_s),
                "damage_penalty_s_per_lap_by_car": dict(event.damage_penalty_s_per_lap_by_car or {}),
                "damage_laps_by_car": dict(event.damage_laps_by_car or {}),
            }
            if event.kind is IncidentKindV373.COLLISION:
                if event.responsible_car_ids:
                    outcome = (
                        "SHARED_RESPONSIBILITY" if len(event.responsible_car_ids) > 1
                        else f"{event.responsible_car_ids[0]}_RESPONSIBLE"
                    )
                    event_payload["investigation_status"] = "DECIDED_IMMEDIATELY"
                    event_payload["decision"] = outcome
                    session.steward_history.append({
                        "event_id": f"{event.incident_id}-DECISION",
                        "lap": lap, "drivers": list(event.driver_names),
                        "action": "DECIDED_IMMEDIATELY", "outcome": outcome,
                        "deadline_lap": lap, "reason": event.reason,
                        "penalties": {key: value.value for key, value in event.penalty_by_car.items()},
                        "appeal_allowed": False,
                    })
                    steward_message = f"DIRECTION DE COURSE — {outcome.replace('_', ' ')} — {event.reason}"
                    flash_kind = "STEWARDS"
                else:
                    investigation_laps = 2 if event.red_flag_required else 1
                    deadline_lap = lap + investigation_laps
                    event_payload["investigation_status"] = "UNDER_INVESTIGATION"
                    event_payload["decision_deadline_lap"] = deadline_lap
                    session.pending_investigations[event.incident_id] = {
                        "event_id": event.incident_id, "lap": lap,
                        "drivers": list(event.driver_names),
                        "deadline_lap": deadline_lap, "reason": event.reason,
                    }
                    session.steward_history.append({
                        "event_id": f"{event.incident_id}-INVESTIGATION",
                        "lap": lap, "drivers": list(event.driver_names),
                        "action": "UNDER_INVESTIGATION", "outcome": "PENDING",
                        "deadline_lap": deadline_lap, "reason": event.reason,
                        "penalties": {}, "appeal_allowed": False,
                    })
                    steward_message = (
                        f"INCIDENT UNDER INVESTIGATION — décision au plus tard au tour {deadline_lap}."
                    )
                    flash_kind = "INCIDENT"
                session.pending_flash_events.append({
                    "event_id": f"{event.incident_id}-STEWARD",
                    "kind": flash_kind, "message": steward_message,
                    "requires_decision": False, "facts": event_payload,
                })
            else:
                session.pending_flash_events.append({
                    "event_id": event.incident_id, "kind": "INCIDENT",
                    "message": f"{', '.join(event.driver_names)} — {event.reason}",
                    "requires_decision": False, "facts": event_payload,
                })
            session.incident_history.append(event_payload)
            for car_id, penalty in event.penalty_by_car.items():
                state = session.penalty_states.get(car_id, PenaltyStateV373())
                updated_state = apply_penalty_v373(state, penalty)
                session.penalty_states[car_id] = updated_state
                new_penalties.add(car_id)
                session.penalty_history.append({
                    "event_id": f"{event.incident_id}-PENALTY-{car_id}",
                    "lap": lap, "car_id": car_id,
                    "driver": driver_names.get(car_id, car_id),
                    "kind": penalty.value, "action": "ISSUED",
                    "seconds": None, "reason": event.reason,
                })
                if penalty is PenaltyKindV373.WARNING:
                    warning_text = f"Avertissement {updated_state.warning_count} — {driver_names.get(car_id, car_id)} : {event.reason}."
                    if updated_state.warning_count % 3 == 0:
                        session.penalty_history.append({
                            "event_id": f"{event.incident_id}-THREE-WARNINGS-{car_id}",
                            "lap": lap, "car_id": car_id,
                            "driver": driver_names.get(car_id, car_id),
                            "kind": PenaltyKindV373.TIME_5_SECONDS.value,
                            "action": "ISSUED_AFTER_THREE_WARNINGS",
                            "seconds": 5.0, "reason": "Trois avertissements cumulés.",
                        })
                        warning_text += " Trois avertissements : pénalité de 5 secondes."
                else:
                    warning_text = f"Pénalité — {driver_names.get(car_id, car_id)} : {penalty.value.replace('_', ' ').lower()}."
                session.pending_flash_events.append({
                    "event_id": f"{event.incident_id}-PENALTY-{car_id}",
                    "kind": "PENALTY", "message": warning_text,
                    "requires_decision": False,
                    "facts": {"car_id": car_id, "penalty": penalty.value, "incident_id": event.incident_id},
                })
            for car_id in event.damage_penalty_s_per_lap_by_car or {}:
                session.damage_repair_pending.add(car_id)
            for car_id in event.retirement_car_ids:
                session.retired_cars[car_id] = event.reason

            if event.red_flag_required:
                session.red_flag_restart_laps.add(lap)
                session.red_flag_until_lap = max(session.red_flag_until_lap, lap)
                session.safety_car_until_lap = min(session.safety_car_until_lap, lap - 1)
            elif event.safety_car_clearance_laps:
                session.safety_car_until_lap = max(
                    session.safety_car_until_lap,
                    lap + event.safety_car_clearance_laps - 1,
                )

        previous_safety_car_active = bool(
            session.current_race_control.get("safety_car_active", False)
        )
        decision = decide_race_control_v373(
            lap=lap, incidents=incidents,
            safety_car_until_lap=session.safety_car_until_lap,
            red_flag_until_lap=session.red_flag_until_lap,
            previous_safety_car_active=previous_safety_car_active,
        )
        if (
            previous_safety_car_active
            and not decision.safety_car_active
            and not decision.red_flag_active
            and decision.restart_procedure.value == "BEHIND_SAFETY_CAR"
            and not session.finish_extension_used
            and session.race_laps - lap < 3
        ):
            session.race_laps = lap + 3
            # Carry forward the final generated weather conditions for the
            # three restart laps; do not fabricate a new weather forecast.
            timeline = session.weather_report.get("timeline")
            if isinstance(timeline, list) and timeline:
                last_weather = dict(timeline[-1])
                for extra_lap in range(len(timeline) + 1, session.race_laps + 1):
                    timeline.append({**last_weather, "lap": extra_lap})
                session.weather_report["timeline_extension"] = {
                    "method": "HOLD_LAST_GENERATED_CONDITIONS",
                    "source_lap": last_weather.get("lap"),
                    "added_laps": 3,
                }
            session.finish_extension_used = True
        previous_flag = session.current_race_control.get("flag", RaceFlagV373.GREEN.value)
        session.current_race_control = {
            "lap": lap, "flag": decision.flag.value,
            "safety_car_active": decision.safety_car_active,
            "red_flag_active": decision.red_flag_active,
            "restart_procedure": decision.restart_procedure.value,
            "reason": decision.reason, "incident_ids": list(decision.incident_ids),
        }
        if previous_flag != decision.flag.value or incidents:
            session.race_control_history.append(dict(session.current_race_control))
        if previous_flag != decision.flag.value:
            session.pending_flash_events.append({
                "event_id": f"RACE-CONTROL-{lap}-{decision.flag.value}",
                "kind": decision.flag.value,
                "message": decision.reason,
                "requires_decision": False,
                "facts": dict(session.current_race_control),
            })

        # Penalty clocks run only on green laps. A drive-through or stop-go
        # served at a pit stop in the preceding completed lap is cleared now.
        pit_car_ids = {event.car_id for event in previous_pits}
        green_lap = not decision.safety_car_active and not decision.red_flag_active
        for car_id, state in list(session.penalty_states.items()):
            if car_id in new_penalties or state.disqualified:
                continue
            if state.pending_time_penalty_s > 0 and car_id in pit_car_ids:
                served_seconds = state.pending_time_penalty_s
                session.race_time_adjustments[car_id] = (
                    session.race_time_adjustments.get(car_id, 0.0) + served_seconds
                )
                session.penalty_history.append({
                    "event_id": f"PENALTY-PIT-SERVICE-{lap}-{car_id}",
                    "lap": lap, "car_id": car_id,
                    "driver": driver_names.get(car_id, car_id),
                    "kind": "TIME_PENALTY", "action": "SERVED_AT_PIT",
                    "seconds": served_seconds, "reason": "Ajout au prochain passage aux stands.",
                })
                state = replace(state, pending_time_penalty_s=0.0)
            if (state.pending_drive_through or state.pending_stop_go) and green_lap and state.remaining_green_laps <= 1:
                # The AI executes the required drive-through / stop-go on the
                # third green lap at the latest, even if no tyre stop is planned.
                service_loss = (
                    (20.0 if state.pending_drive_through else 0.0)
                    + (10.0 if state.pending_stop_go else 0.0)
                )
                session.pending_penalty_service_by_lap.setdefault(lap, {})[car_id] = service_loss
                session.penalty_history.append({
                    "event_id": f"PENALTY-SERVED-{lap}-{car_id}",
                    "lap": lap, "car_id": car_id,
                    "driver": driver_names.get(car_id, car_id),
                    "kind": "DRIVE_THROUGH" if state.pending_drive_through else "STOP_GO_10_SECONDS",
                    "action": "SERVED_AS_TIME_LOSS", "seconds": service_loss,
                    "reason": "Pénalité purgée dans le délai réglementaire.",
                })
                session.pending_flash_events.append({
                    "event_id": f"PENALTY-SERVED-{lap}-{car_id}", "kind": "PENALTY",
                    "message": f"Pénalité purgée — {driver_names.get(car_id, car_id)} : passage de pénalité simulé.",
                    "requires_decision": False,
                    "facts": {"car_id": car_id, "service_loss_s": service_loss},
                })
                state = advance_penalty_v373(state, green_lap=False, pit_stop_served=True)
            else:
                state = advance_penalty_v373(state, green_lap=green_lap)
            session.penalty_states[car_id] = state
            if state.disqualified:
                session.disqualified_cars.add(car_id)
                session.penalty_history.append({
                    "event_id": f"DSQ-{lap}-{car_id}",
                    "lap": lap, "car_id": car_id,
                    "driver": driver_names.get(car_id, car_id),
                    "kind": "DISQUALIFICATION", "action": "DISQUALIFIED",
                    "seconds": None, "reason": "Pénalité de passage non purgée en trois tours verts.",
                })
                session.pending_flash_events.append({
                    "event_id": f"DSQ-{lap}-{car_id}", "kind": "PENALTY",
                    "message": f"Disqualification — {driver_names.get(car_id, car_id)} : pénalité non purgée dans les trois tours verts.",
                    "requires_decision": False,
                    "facts": {"car_id": car_id, "penalty": "DISQUALIFICATION"},
                })

        return decision.safety_car_active or decision.red_flag_active

    def incident_effect_source(lap, previous_standings, previous_ledger, previous_pits):
        """Pass the already-decided current-lap incident effects into the physical engine."""
        effects: dict[str, dict[str, Any]] = {}
        if lap not in session.applied_incident_effect_laps:
            session.applied_incident_effect_laps.add(lap)
            events_for_lap = [event for event in session.incident_history if event["lap"] == lap]
        else:
            events_for_lap = []
        for event in events_for_lap:
            for car_id, loss in event.get("time_loss_by_car_s", {}).items():
                row = effects.setdefault(car_id, {
                    "time_loss_s": 0.0, "damage_penalty_s_per_lap": 0.0,
                    "damage_laps": 0, "retired": False, "disqualified": False,
                    "reason": event["reason"],
                })
                row["time_loss_s"] += float(loss)
            for car_id, damage in event.get("damage_penalty_s_per_lap_by_car", {}).items():
                row = effects.setdefault(car_id, {
                    "time_loss_s": 0.0, "damage_penalty_s_per_lap": 0.0,
                    "damage_laps": 0, "retired": False, "disqualified": False,
                    "reason": event["reason"],
                })
                if float(damage) >= row["damage_penalty_s_per_lap"]:
                    row["damage_penalty_s_per_lap"] = float(damage)
                    row["damage_laps"] = int(event.get("damage_laps_by_car", {}).get(car_id, 0))
            for car_id in event.get("retired", []):
                row = effects.setdefault(car_id, {
                    "time_loss_s": 0.0, "damage_penalty_s_per_lap": 0.0,
                    "damage_laps": 0, "retired": False, "disqualified": False,
                    "reason": event["reason"],
                })
                row["retired"] = True
                row["reason"] = event["reason"]
        pit_car_ids_for_repair = {event.car_id for event in previous_pits}
        for car_id in tuple(session.damage_repair_pending):
            if car_id in pit_car_ids_for_repair and car_id not in session.retired_cars:
                row = effects.setdefault(car_id, {
                    "time_loss_s": 0.0, "damage_penalty_s_per_lap": 0.0,
                    "damage_laps": 0, "retired": False, "disqualified": False,
                    "reason": "Réparation effectuée aux stands.",
                })
                row["repair_damage"] = True
                session.damage_repair_pending.discard(car_id)
        for car_id, service_loss in session.pending_penalty_service_by_lap.get(lap, {}).items():
            row = effects.setdefault(car_id, {
                "time_loss_s": 0.0, "damage_penalty_s_per_lap": 0.0,
                "damage_laps": 0, "retired": False, "disqualified": False,
                "reason": "Pénalité de passage purgée.",
            })
            row["time_loss_s"] += float(service_loss)
        for car_id in session.disqualified_cars:
            row = effects.setdefault(car_id, {
                "time_loss_s": 0.0, "damage_penalty_s_per_lap": 0.0,
                "damage_laps": 0, "retired": False, "disqualified": False,
                "reason": "Pénalité non purgée dans le délai réglementaire.",
            })
            row["disqualified"] = True
        effects["__race_control__"] = dict(session.current_race_control)
        return effects

    def lap_control(lap, previous_standings, previous_ledger, previous_pits):
        with session.lock:
            session.current_lap = lap
            session.race_laps = max(session.race_laps, lap)
            session.waiting = True
            session.status = "running"
            session.snapshot = _build_live_state(
                session, lap, previous_standings, previous_ledger, previous_pits, race_config
            )
            session.snapshot["current_lap"] = lap
            session.snapshot["waiting_for_player"] = True
            session.snapshot["pending_commands"] = list(session.commands.get(lap, {}).keys())
            session.wake.clear()
        session.wake.wait(timeout=session.tick_seconds)
        with session.lock:
            directives = session.commands.pop(lap, {})
            session.waiting = False
            if session.status == "running":
                session.snapshot["waiting_for_player"] = False
            return {
                "pit_compounds": ({session.player_car_id: directives["pit_compound"]}
                                  if "pit_compound" in directives else {}),
                "engine_modes": ({session.player_car_id: directives["engine_mode"]}
                                 if "engine_mode" in directives else {}),
            }

    def run():
        try:
            def capture_segmented_progress(timestamp_s, car_rows):
                # V373 longitudinal progress is retained as-is. Lateral position
                # is never inferred; V466 forwards only a complete explicit frame.
                lateral_available = (
                    len(car_rows) == 18
                    and all(row.get("lateral_offset_m") is not None for row in car_rows)
                )
                with session.lock:
                    session.segmented_progress_snapshots.append({
                        "timestamp_s": float(timestamp_s),
                        "cars": [dict(row) for row in car_rows],
                    })
                    session.snapshot["segmented_progress"] = {
                        "source": "V373_SIMULATION_GENERATED_LONGITUDINAL_SEGMENTS",
                        "snapshot_count": len(session.segmented_progress_snapshots),
                        "latest_timestamp_s": float(timestamp_s),
                        "latest_active_car_count": len(car_rows),
                        "segment_interval_s": 0.5,
                        "lateral_position_available": lateral_available,
                        "duel_resolution_published": False,
                    }
                presence_ingress = getattr(session, "duel_presence_ingress", None)
                if presence_ingress is not None:
                    presence = presence_ingress.record_rows_and_detect(
                        timestamp_s, car_rows, race_laps=session.race_laps,
                    )
                    with session.lock:
                        session.snapshot["duel_presence"] = presence
                geometric_ingress = getattr(session, "duel_telemetry_ingress", None)
                if geometric_ingress is not None:
                    handoff = forward_explicit_lateral_snapshot_v466(
                        geometric_ingress, timestamp_s, car_rows,
                        race_laps=session.race_laps,
                    )
                    with session.lock:
                        session.snapshot["duel_geometry_handoff"] = handoff

            result = simulate_event_driven_race_v101(
                race_cars, race_config,
                event_context_source=event_context_source,
                lap_control_source=lap_control,
                incident_effect_source=incident_effect_source,
                progress_snapshot_sink=capture_segmented_progress,
            )
            with session.lock:
                # Time penalties not served at a pit stop are added to the final time.
                # Any drive-through / stop-go still outstanding at the chequered flag
                # is a disqualification, even if its three-lap deadline had not elapsed.
                for car_id, penalty_state in list(session.penalty_states.items()):
                    if penalty_state.pending_time_penalty_s > 0:
                        session.race_time_adjustments[car_id] = (
                            session.race_time_adjustments.get(car_id, 0.0)
                            + penalty_state.pending_time_penalty_s
                        )
                        session.penalty_history.append({
                            "event_id": f"PENALTY-FINAL-TIME-{car_id}",
                            "lap": session.race_laps, "car_id": car_id,
                            "driver": next((car.profile.driver for car in race_cars if car.car_id == car_id), car_id),
                            "kind": "TIME_PENALTY", "action": "ADDED_TO_FINAL_TIME",
                            "seconds": penalty_state.pending_time_penalty_s,
                            "reason": "Pénalité non purgée aux stands avant l'arrivée.",
                        })
                        session.penalty_states[car_id] = replace(
                            penalty_state, pending_time_penalty_s=0.0
                        )
                    if penalty_state.pending_drive_through or penalty_state.pending_stop_go:
                        session.disqualified_cars.add(car_id)
                        session.penalty_history.append({
                            "event_id": f"PENALTY-FINAL-DSQ-{car_id}",
                            "lap": session.race_laps, "car_id": car_id,
                            "driver": next((car.profile.driver for car in race_cars if car.car_id == car_id), car_id),
                            "kind": "DISQUALIFICATION", "action": "DISQUALIFIED_AT_FINISH",
                            "seconds": None,
                            "reason": "Drive-through / Stop & Go non purgé avant l'arrivée.",
                        })
                for investigation_id, pending in list(session.pending_investigations.items()):
                    decision_record = {
                        "event_id": f"{investigation_id}-FINAL-AT-FINISH",
                        "lap": session.race_laps, "drivers": list(pending["drivers"]),
                        "action": "DECIDED_AT_FINISH", "outcome": "RACING_INCIDENT",
                        "deadline_lap": pending["deadline_lap"],
                        "reason": "Aucune faute causale établie avant l'arrivée.",
                        "penalties": {}, "appeal_allowed": False,
                    }
                    session.steward_history.append(decision_record)
                    session.pending_investigations.pop(investigation_id, None)

                session.final_classification = _adjust_live_standings_v373(
                    session, [_standing(row) for row in result.final_standings],
                    finished=True,
                )
                session.status = "completed"
                session.snapshot["lap"] = session.race_laps
                session.snapshot["current_lap"] = session.race_laps
                session.snapshot["standings"] = session.final_classification
                session.snapshot["player"] = next(
                    (row for row in session.final_classification
                     if row["car_id"] == session.player_car_id), None
                )
                session.snapshot["waiting_for_player"] = False
                session.snapshot["next_flash"] = None
                session.snapshot["race_control"] = dict(session.current_race_control)
                session.snapshot["segmented_progress"] = {
                    "source": "V373_SIMULATION_GENERATED_LONGITUDINAL_SEGMENTS",
                    "snapshot_count": len(session.segmented_progress_snapshots),
                    "car_sample_count": sum(len(row["cars"]) for row in session.segmented_progress_snapshots),
                    "segment_interval_s": 0.5,
                    "lateral_position_available": False,
                    "duel_resolution_published": False,
                }
                session.snapshot["incident_history"] = list(session.incident_history)
                session.snapshot["steward_history"] = list(session.steward_history)
                session.snapshot["pending_investigations"] = list(session.pending_investigations.values())
                session.snapshot["penalty_history"] = list(session.penalty_history)
                session.snapshot["race_control_history"] = list(session.race_control_history)
                session.snapshot["penalties"] = _penalty_rows_v373(
                    session, {car.car_id: car.profile.driver for car in race_cars}
                )
        except Exception as error:
            with session.lock:
                session.status = "error"
                session.error = str(error)
                session.snapshot["waiting_for_player"] = False

    session.thread = Thread(target=run, name=f"f1-race-{sid[:8]}", daemon=True)
    session.thread.start()
    return {"session_id": sid, "gp": gp, "player_driver": player_driver,
            "race_laps": plan.config.race_laps, "status": "starting",
            "vehicle_potential_applied": True, "vehicle_potential_source": "V92/V120",
            "driver_chronometry": chrono_report,
            "circuit_affinity": affinity_report,
            "opponent_ai": opponent_ai_summary,
            "starting_grid": starting_grid_report,
            "live_rain_physics": rain_physics_report,
            "message": "Grand Prix lancé sur le moteur de course réel."}


def publish_geometric_duel_results_v261(session_id: str, results) -> dict[str, Any]:
    """Queue only explicit V155 geometric duel outcomes for the live replay UI.

    The caller must provide results from synchronized intra-lap telemetry.
    V261 never derives a pass or defence from standings or lap-time gaps.
    """
    signals = duel_results_to_signals_v462(results)
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise ValueError("Unknown live race session")
    added = 0
    with session.lock:
        if session.status not in ("starting", "running"):
            raise ValueError("The live race is not accepting geometric duel results")
        known_car_ids = {car.car_id for car in getattr(session, "race_cars", ())}
        for signal in signals:
            attacker = signal.facts["attacker_id"]
            defender = signal.facts["defender_id"]
            if attacker not in known_car_ids or defender not in known_car_ids:
                raise ValueError("V155 duel result references a car outside this 18-car session")
            if signal.lap > session.race_laps:
                raise ValueError("V155 duel result is beyond the live race distance")
        existing = {item.get("event_id") for item in session.pending_flash_events}
        existing.update(session.shown_event_ids)
        for signal in signals:
            if signal.event_id in existing:
                continue
            session.pending_flash_events.append({
                "event_id": signal.event_id,
                "lap": signal.lap,
                "kind": signal.kind,
                "message": signal.message,
                "requires_decision": signal.requires_decision,
                "facts": dict(signal.facts),
            })
            existing.add(signal.event_id)
            added += 1
        session.wake.set()
    return {"session_id": session_id, "accepted": added, "source": "V155_V462_EXPLICIT_GEOMETRIC_DUEL"}


def publish_duel_opportunities_v261(session_id: str, crossings) -> dict[str, Any]:
    """Publish V92/V465 duel presence only; do not decide overtake success."""
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise ValueError("Unknown live race session")
    added = 0
    with session.lock:
        if session.status not in ("starting", "running"):
            raise ValueError("The live race is not accepting duel-presence events")
        known_car_ids = {car.car_id for car in getattr(session, "race_cars", ())}
        driver_by_car = {
            car.car_id: car.profile.driver
            for car in getattr(session, "race_cars", ())
        }
        existing = {item.get("event_id") for item in session.pending_flash_events}
        existing.update(session.shown_event_ids)
        for crossing in crossings:
            if crossing.circuit != session.gp:
                raise ValueError("V465 duel presence references a different circuit")
            if crossing.attacker_car_id not in known_car_ids or crossing.defender_car_id not in known_car_ids:
                raise ValueError("V465 duel presence references a car outside this 18-car session")
            if crossing.lap < 1 or crossing.lap > session.race_laps:
                raise ValueError("V465 duel presence is outside the live race distance")
            event_id = (
                f"DUEL-OPPORTUNITY-{crossing.lap}-{crossing.window_id}-"
                f"{crossing.attacker_car_id}-{crossing.defender_car_id}"
            )
            if event_id in existing:
                continue
            attacker = driver_by_car.get(crossing.attacker_car_id, crossing.attacker_car_id)
            defender = driver_by_car.get(crossing.defender_car_id, crossing.defender_car_id)
            facts = {
                "attacker_id": crossing.attacker_car_id,
                "defender_id": crossing.defender_car_id,
                "window_id": crossing.window_id,
                "observed_gap_s": crossing.observed_gap_s,
                "source": "V92_V465_LIVE_DUEL_PRESENCE",
                "success_decided": False,
            }
            flash = {
                "event_id": event_id,
                "lap": crossing.lap,
                "kind": "OVERTAKE_OPPORTUNITY",
                "message": f"Duel détecté — {attacker} attaque {defender}.",
                "requires_decision": False,
                "facts": facts,
            }
            session.pending_flash_events.append(flash)
            # Surface the first duel banner immediately without releasing the
            # player's lap-control wait; later events remain queued in order.
            if "lap" in session.snapshot and session.snapshot.get("next_flash") is None:
                session.snapshot["next_flash"] = dict(flash)
                session.shown_event_ids.add(event_id)
            session.duel_presence_history.append(dict(facts, lap=crossing.lap))
            existing.add(event_id)
            added += 1
        # A duel flash is informational; it must not release the player's lap-control wait.
    return {
        "session_id": session_id,
        "accepted": added,
        "source": "V92_18_WINDOWS_V465_DUEL_PRESENCE_ONLY",
        "success_calculator_modified": False,
    }


def create_live_duel_telemetry_ingress_v261(
    session_id: str,
    *,
    circuit_length_m: float,
    windows: tuple[PassingWindowGeometryV155, ...],
    driver_context: Mapping[str, DriverDuelContextV155],
    provenance: str = "SIMULATION_GENERATED",
) -> LiveDuelTelemetryIngressV464:
    """Bind synchronized intra-lap telemetry directly to one active V261 session."""
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise KeyError("Unknown race session")
    with session.lock:
        if session.status not in ("starting", "running"):
            raise ValueError("A duel telemetry ingress requires an active live race")
        car_ids = tuple(car.car_id for car in getattr(session, "race_cars", ()))
        if len(car_ids) != 18:
            raise ValueError("The live race does not expose its complete 18-car grid")
        ingress = LiveDuelTelemetryIngressV464(
            session_id=session_id,
            circuit=session.gp,
            circuit_length_m=circuit_length_m,
            car_ids=car_ids,
            windows=windows,
            driver_context=driver_context,
            publish=publish_geometric_duel_results_v261,
            provenance=provenance,
        )
        session.duel_telemetry_ingress = ingress
        session.snapshot["duel_telemetry"] = {
            "source": "V464_SYNCHRONIZED_INTRA_LAP_TELEMETRY",
            "provenance": provenance,
            "connected": True,
            "duels_resolved": 0,
        }
        return ingress


def process_live_duel_telemetry_v261(
    session_id: str, snapshot: RuntimeSnapshotV158, *, resolve: bool = False
) -> dict[str, Any]:
    """Record a synchronized telemetry frame and optionally resolve its duel window."""
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise KeyError("Unknown race session")
    with session.lock:
        if session.status not in ("starting", "running"):
            raise ValueError("The live race is not accepting duel telemetry")
        ingress = getattr(session, "duel_telemetry_ingress", None)
        race_laps = session.race_laps
        if ingress is None:
            raise ValueError("No V464 duel telemetry ingress is connected")
    # Resolve outside the session lock: the publish callback acquires that lock.
    ingress.record_snapshot(snapshot)
    result = ingress.resolve_and_publish(race_laps=race_laps) if resolve else None
    if result is not None:
        with session.lock:
            if session.status not in ("starting", "running"):
                raise ValueError("The live race ended while duel telemetry was resolving")
            session.snapshot["duel_telemetry"] = {
                "source": "V464_SYNCHRONIZED_INTRA_LAP_TELEMETRY",
                "provenance": result["provenance"],
                "connected": True,
                "snapshots": result["snapshots"],
                "duels_resolved": result["duels_resolved"],
                "signals_validated": result["signals_validated"],
                "last_publish": result["publish_result"],
            }
    return {
        "session_id": session_id,
        "recorded": True,
        "resolved": resolve,
        "resolution": result,
    }


def get_live_race_v261(session_id: str) -> dict[str, Any]:
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise KeyError("Unknown race session")
    with session.lock:
        return {
            "session_id": session.session_id, "gp": session.gp,
            "player_driver": session.player_driver, "status": session.status,
            "current_lap": session.current_lap, "race_laps": session.race_laps,
            "waiting_for_player": session.waiting, "snapshot": dict(session.snapshot),
            "final_classification": list(session.final_classification),
            "error": session.error,
        }


def queue_player_command_v261(session_id: str, command: Mapping[str, Any]) -> dict[str, Any]:
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise KeyError("Unknown race session")
    if not isinstance(command, Mapping):
        raise ValueError("A command object is required")
    allowed = {"engine_mode", "pit_compound", "continue"}
    if set(command) - allowed:
        raise ValueError("Unsupported player command")
    if "continue" in command and command["continue"] is not True:
        raise ValueError("The continue command must be explicitly true")
    with session.lock:
        if session.status not in ("starting", "running"):
            raise ValueError("The race is not accepting commands")
        if command.get("continue") is True and not session.waiting:
            raise ValueError("The race can only be continued during a player decision window")
        target_lap = session.current_lap if session.waiting else session.current_lap + 1
        if target_lap < 1 or target_lap > session.race_laps:
            raise ValueError("There is no upcoming lap for this command")
        if "engine_mode" in command:
            if command["engine_mode"] not in ENGINE_MODES:
                raise ValueError("Invalid engine mode")
            session.commands.setdefault(target_lap, {})["engine_mode"] = command["engine_mode"]
        if "pit_compound" in command:
            if command["pit_compound"] not in SLICK_COMPOUNDS:
                raise ValueError("Only validated dry slick compounds are available")
            session.commands.setdefault(target_lap, {})["pit_compound"] = command["pit_compound"]
        if command.get("continue") is True:
            session.wake.set()
        return {"accepted": True, "applies_on_lap": target_lap,
                "commands": list(session.commands.get(target_lap, {}).keys())}


def ask_race_engineer_v261(session_id: str, topic: str) -> dict[str, Any]:
    with _SESSIONS_LOCK:
        session = _SESSIONS.get(session_id)
    if session is None:
        raise KeyError("Unknown race session")
    with session.lock:
        state = dict(session.snapshot.get("engineer_state", {}))
    if not state:
        return {"available": False, "message": "Aucune donnée de course terminée n'est encore disponible."}
    return answer_engineer_question_v258(topic, state)


__all__ = [
    "start_live_race_v261", "get_live_race_v261",
    "queue_player_command_v261", "ask_race_engineer_v261",
    "publish_geometric_duel_results_v261",
    "create_live_duel_telemetry_ingress_v261",
    "process_live_duel_telemetry_v261",
]
