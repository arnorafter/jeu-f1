"""V261 — in-memory interactive single-GP session on the validated V101 engine.

A worker runs the real 18-car V101 simulation. At each lap boundary it publishes
only completed-lap observations, briefly accepts player commands, and resumes
automatically. No sample standings or hidden setup/weather data are fabricated.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from threading import Event, RLock, Thread
from time import monotonic, sleep, time
from typing import Any, Mapping
from uuid import uuid4

from V92.f1_vehicle_potential_v92 import prepare_grid_v92
from f1_event_driven_race_engine_v101 import (
    ENGINE_MODES, SLICK_COMPOUNDS, simulate_event_driven_race_v101,
)
from V298.live_race_weather_v298 import observe_live_weather_v298, prepare_live_weather_v298
from V315.live_rain_config_v315 import prepare_live_rain_config_v315
from V187.f1_starting_grid_v187 import build_starting_grid_v187
from V258.live_grand_prix_interaction_v258 import (
    RaceSignalV258, answer_engineer_question_v258, select_next_flash_v258,
)
from safety_car_restart_policy_v455 import (
    SafetyCarRestartActionV455,
    decide_safety_car_restart_v455,
)
from f1_start_procedure_v210 import (
    FALSE_START_PENALTY_S,
    build_start_signal_v210,
    classify_reaction_v210,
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


RESTART_RED_FLAG_COUNTDOWN_SECONDS = 30
RESTART_START_LIGHTS_SECONDS = 2.5  # legacy UI/test compatibility; V210 timing governs the restart


@dataclass(frozen=True)
class _RaceControlDecisionV261:
    active: bool
    restart_laps: int = 0
    restart_grid: bool = False
    start_delay_s: float = 0.0
    start_car_id: str | None = None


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
    race_control_banner: dict[str, Any] | None = None
    restart_start_event: Event = field(default_factory=Event)
    restart_start_phase: str | None = None
    restart_start_clicked_at: float | None = None
    restart_start_lights_out_at: float | None = None
    error: str | None = None
    final_classification: list[dict[str, Any]] = field(default_factory=list)
    lock: RLock = field(default_factory=RLock)
    wake: Event = field(default_factory=Event)
    thread: Thread | None = None


_SESSIONS: dict[str, _Session] = {}
_SESSIONS_LOCK = RLock()
_ACTIVE_SESSION: str | None = None



def _observe_session_weather_v261(session: _Session, lap: int) -> dict[str, Any]:
    """Carry the last generated weather observation through any added restart laps."""
    timeline = session.weather_report.get("timeline", ())
    if not timeline:
        raise ValueError("V261 live session has no generated weather timeline")
    source_lap = min(lap, len(timeline))
    weather = observe_live_weather_v298(session.weather_report, source_lap)
    return {
        **weather,
        "lap": lap,
        "source_lap": source_lap,
        "carried_forward": source_lap != lap,
    }


def _build_live_state(session: _Session, lap: int, standings, ledger, pits, config) -> dict[str, Any]:
    rows = sorted(standings, key=lambda row: row.position)
    rain_physics = session.weather_report.get("live_rain_physics", {})
    rain_physics_active_this_lap = (
        bool(rain_physics.get("physics_applied"))
        and lap in rain_physics.get("rain_laps", ())
    )
    own = next((row for row in rows if row.car_id == session.player_car_id), None)
    if own is None:
        weather = _observe_session_weather_v261(session, lap)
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
            "race_control_banner": dict(session.race_control_banner) if session.race_control_banner else None,
        }
    player_ledger = next((row for row in ledger if row.car_id == session.player_car_id and row.lap == lap - 1), None)
    pit_ids = {event.car_id for event in pits}
    signals: list[RaceSignalV258] = []
    sc_now = any(row.safety_car for row in ledger)
    weather = _observe_session_weather_v261(session, lap)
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
    old = {row.car_id: row for row in session.previous_standings}
    for row in rows:
        prior = old.get(row.car_id)
        if prior is not None and row.car_id not in pit_ids and prior.completed_laps == row.completed_laps and row.position < prior.position:
            signals.append(RaceSignalV258(
                f"position-gain-{row.car_id}-lap-{lap-1}", lap-1,
                "OVERTAKE_CONFIRMED", f"{row.driver} gagne une position en piste.",
                75, False, {"driver": row.driver, "from_position": prior.position,
                            "to_position": row.position, "lap": lap-1},
            ))
    flash = select_next_flash_v258(signals, max(1, lap-1), session.shown_event_ids)
    if flash is not None:
        session.shown_event_ids.add(flash.event_id)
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
        "race_control_banner": dict(session.race_control_banner) if session.race_control_banner else None,
        "standings": [_standing(row) for row in rows],
        "player": _standing(own),
        "player_physics": _ledger(player_ledger) if player_ledger else None,
        "engineer_state": state,
        "next_flash": None if flash is None else {
            "event_id": flash.event_id, "kind": flash.kind,
            "message": flash.message, "requires_decision": flash.requires_decision,
            "facts": dict(flash.facts),
        },
        "future_information_used": False, "hidden_optima_accessed": False,
        "wet_race_enabled": bool(session.weather_report.get("wet_race_enabled")),
        "weather": weather,
        "weather_physics_applied": rain_physics_active_this_lap,
        "driver_chronometry": dict(session.driver_chronometry),
        "circuit_affinity": dict(session.circuit_affinity),
    }



def _publish_restart_start_banner_v261(session: _Session, banner: dict[str, Any]) -> None:
    with session.lock:
        session.race_control_banner = dict(banner)
        snapshot = getattr(session, "snapshot", None)
        if isinstance(snapshot, dict):
            snapshot["race_control_banner"] = dict(banner)


def _run_manual_restart_start_v261(session: _Session, lap: int) -> float:
    """Run the V210-approved five-light restart; only anticipation costs 5 s."""
    session.restart_start_event.clear()
    session.restart_start_clicked_at = None
    session.restart_start_lights_out_at = None
    session.restart_start_phase = "countdown"
    countdown_end_ms = int((time() + RESTART_RED_FLAG_COUNTDOWN_SECONDS) * 1000)
    _publish_restart_start_banner_v261(session, {
        "kind": "restart", "title": "NOUVEAU DÉPART ARRÊTÉ",
        "message": "Les voitures se replacent sur la grille. Départ dans 30 secondes.",
        "phase": "countdown", "countdown_ends_at_ms": countdown_end_ms,
        "lap": lap, "remaining_laps": 3,
    })
    sleep(RESTART_RED_FLAG_COUNTDOWN_SECONDS)

    # Reuse the validated V210 timeline and classification bands. A stable seed
    # makes the 1–3 s lights-out delay reproducible for this restart.
    session_seed = sum(
        (index + 1) * ord(char)
        for index, char in enumerate(str(getattr(session, "session_id", "restart")))
    )
    signal = build_start_signal_v210(seed=session_seed + lap)
    sleep(signal.blue_prestart_duration_s)

    def pressed_before_lights_out() -> bool:
        return session.restart_start_event.is_set()

    for light_number in range(1, 6):
        session.restart_start_phase = "lights"
        _publish_restart_start_banner_v261(session, {
            "kind": "restart", "title": "DÉPART ARRÊTÉ",
            "message": f"Feux rouges : {light_number}/5.",
            "phase": "lights", "red_lights_on": light_number,
            "lap": lap, "remaining_laps": 3,
        })
        if light_number < 5:
            if session.restart_start_event.wait(timeout=1.0) or pressed_before_lights_out():
                break
        else:
            if session.restart_start_event.wait(
                timeout=signal.lights_out_delay_after_fifth_red_s
            ) or pressed_before_lights_out():
                break

    if pressed_before_lights_out():
        delay = FALSE_START_PENALTY_S
        result_title = "FAUX DÉPART"
        result_message = "Départ anticipé avant l'extinction des cinq feux. Pénalité : 5 secondes."
    else:
        session.restart_start_phase = "lights_out"
        session.restart_start_lights_out_at = monotonic()
        _publish_restart_start_banner_v261(session, {
            "kind": "restart", "title": "FEUX ÉTEINTS — DÉPART !",
            "message": "Les feux sont éteints. Appuie sur DÉPART pour lancer ta voiture.",
            "phase": "lights_out", "lap": lap, "remaining_laps": 3,
        })
        session.restart_start_event.wait()
        clicked_at = session.restart_start_clicked_at
        if clicked_at is None:
            clicked_at = monotonic()
        reaction = max(0.0, clicked_at - session.restart_start_lights_out_at)
        category = classify_reaction_v210(reaction)
        delay = 0.0
        result_title = "BON DÉPART !" if category != "POOR" else "DÉPART LENT"
        result_message = (
            f"Réaction : {reaction:.2f} s ({category.lower()}). "
            "Aucune pénalité de temps pour une réaction après l'extinction."
        )

    session.restart_start_phase = "completed"
    _publish_restart_start_banner_v261(session, {
        "kind": "restart", "title": result_title,
        "message": result_message + " La course reprend pour trois tours.",
        "phase": "completed", "lap": lap, "remaining_laps": 3,
        "start_delay_s": delay,
    })
    return delay


def _build_race_control_source_v261(session: _Session, config):
    """Apply V455 to explicit scheduled SC laps and publish truthful UI banners.

    This adapter does not generate incidents or SC deployments: it consumes
    only the Safety Car laps already present in the validated race config.
    """
    scheduled_laps = frozenset(config.safety_car_laps)
    scheduled_race_laps = config.race_laps
    restart_laps_remaining = 0

    def decide(lap, previous_standings):
        nonlocal restart_laps_remaining
        deployed = lap in scheduled_laps
        if restart_laps_remaining > 0:
            decision = decide_safety_car_restart_v455(
                race_laps=scheduled_race_laps,
                current_lap=lap,
                safety_car_deployed=deployed,
                sprint_active=True,
            )
            remaining = restart_laps_remaining
            restart_laps_remaining -= 1
            if remaining == 3:
                start_delay = _run_manual_restart_start_v261(session, lap)
                return _RaceControlDecisionV261(
                    active=False, restart_grid=True,
                    start_delay_s=start_delay, start_car_id=session.player_car_id,
                )
            message = (
                f"Tour de reprise {4 - remaining}/3. "
                "La course se termine au terme des trois tours."
            )
            if decision.action == SafetyCarRestartActionV455.FINISH_AT_SPRINT_END:
                message += " Nouvelle demande de Safety Car ignorée."
            _publish_restart_start_banner_v261(session, {
                "kind": "restart",
                "title": "REPRISE — 3 TOURS",
                "message": message,
                "phase": "racing",
                "lap": lap,
                "remaining_laps": remaining,
            })
            return _RaceControlDecisionV261(active=False)

        decision = decide_safety_car_restart_v455(
            race_laps=scheduled_race_laps,
            current_lap=lap,
            safety_car_deployed=deployed,
        )
        with session.lock:
            if decision.action == SafetyCarRestartActionV455.RED_FLAG_THREE_LAP_RESTART:
                restart_laps_remaining = 3
                session.race_laps = max(session.race_laps, lap + 3)
                session.race_control_banner = {
                    "kind": "red_flag",
                    "title": "DRAPEAU ROUGE",
                    "message": (
                        "Course interrompue après la neutralisation. "
                        "Nouveau départ arrêté dans 30 secondes, puis trois tours."
                    ),
                    "lap": lap,
                    "remaining_laps": 3,
                }
            elif decision.action == SafetyCarRestartActionV455.NORMAL_SAFETY_CAR:
                session.race_control_banner = {
                    "kind": "safety_car",
                    "title": "SAFETY CAR DÉPLOYÉE",
                    "message": "Course neutralisée. La direction de course contrôle la reprise.",
                    "lap": lap,
                    "remaining_laps": 0,
                }
            else:
                session.race_control_banner = None
        return _RaceControlDecisionV261(
            active=deployed,
            restart_laps=decision.restart_laps,
        )

    return decide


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
        session.circuit_affinity = affinity_report
        _SESSIONS[sid] = session
        _ACTIVE_SESSION = sid

    def lap_control(lap, previous_standings, previous_ledger, previous_pits):
        with session.lock:
            session.current_lap = lap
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
            race_control_source = _build_race_control_source_v261(session, race_config)
            result = simulate_event_driven_race_v101(
                race_cars, race_config,
                event_source=race_control_source,
                lap_control_source=lap_control,
            )
            with session.lock:
                session.final_classification = [_standing(row) for row in result.final_standings]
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
    allowed = {"engine_mode", "pit_compound", "continue", "restart_start"}
    if set(command) - allowed:
        raise ValueError("Unsupported player command")
    if "continue" in command and command["continue"] is not True:
        raise ValueError("The continue command must be explicitly true")
    if "restart_start" in command and command["restart_start"] is not True:
        raise ValueError("The restart_start command must be explicitly true")
    with session.lock:
        if session.status not in ("starting", "running"):
            raise ValueError("The race is not accepting commands")
        if command.get("restart_start") is True:
            if session.restart_start_phase not in ("lights", "lights_out"):
                raise ValueError("The manual restart button is only available during the start lights")
            if session.restart_start_event.is_set():
                raise ValueError("The restart start button has already been pressed")
            session.restart_start_clicked_at = monotonic()
            session.restart_start_event.set()
            return {"accepted": True, "restart_start_requested": True,
                    "start_phase": session.restart_start_phase}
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
]
