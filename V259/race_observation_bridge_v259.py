"""V259 — factual live-race observation bridge for V101/V258.

Builds player-safe engineer facts and event flashes from completed V101 lap
records. It deliberately does not predict overtakes, weather, tyre windows,
pit strategy, or hidden setup values.
"""
from __future__ import annotations

from typing import Any, Mapping

from V101.f1_event_driven_race_engine_v101 import RaceResultV91

from V258.live_grand_prix_interaction_v258 import (
    RaceSignalV258, answer_engineer_question_v258, select_next_flash_v258,
)


def _rows_for_lap(result: RaceResultV91, lap: int):
    rows = [row for row in result.lap_standings if row.lap == lap]
    if len(rows) != 18:
        raise ValueError(f"Lap {lap} must have exactly 18 classified observations")
    return sorted(rows, key=lambda row: row.position)


def build_engineer_observation_v259(
    result: RaceResultV91,
    lap: int,
    player_car_id: str,
    *,
    observed_weather: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build only observed facts from one completed lap; no future information."""
    if type(lap) is not int or lap < 1:
        raise ValueError("Lap must be a positive integer")
    rows = _rows_for_lap(result, lap)
    own = next((row for row in rows if row.car_id == player_car_id), None)
    if own is None:
        raise ValueError("Player car is absent from the requested lap")
    ledger = {
        row.car_id: row for row in result.physics_ledger if row.lap == lap
    }
    player_ledger = ledger.get(player_car_id)
    rivals = [
        {
            "driver": row.driver,
            "team": row.team,
            "position": row.position,
            "gap_to_leader_s": row.gap_to_leader_s,
            "gap_to_player_s": round(row.elapsed_s - own.elapsed_s, 3),
            "last_lap_s": row.last_lap_s,
            "compound": row.compound,
            "rubber_remaining_percent": row.rubber_remaining_percent,
            "pit_stops": row.pit_stops,
        }
        for row in rows if row.car_id != player_car_id
    ]
    state: dict[str, Any] = {
        "rivals": rivals,
        "positions": {row.driver: row.position for row in rows},
        "gaps": {row.driver: round(row.elapsed_s - own.elapsed_s, 3)
                 for row in rows if row.car_id != player_car_id},
        "recent_lap_times": {row.driver: row.last_lap_s for row in rows},
        "tyre_states": {
            "compound": own.compound,
            "rubber_remaining_percent": own.rubber_remaining_percent,
            "pit_stops": own.pit_stops,
        },
        "wear_percent": {
            "rubber_remaining": own.rubber_remaining_percent,
        },
        "current_strategy": {
            "compound": own.compound,
            "pit_stops_completed": own.pit_stops,
        },
        "stint_history": [
            {
                "lap": event.lap,
                "compound_before": event.compound_before,
                "compound_fitted": event.compound_fitted,
                "total_loss_s": event.total_loss_s,
            }
            for event in result.pit_events
            if event.car_id == player_car_id and event.lap <= lap
        ],
        "rival_pit_stops": [
            {
                "lap": event.lap, "driver": event.driver,
                "team": event.team, "compound_fitted": event.compound_fitted,
            }
            for event in result.pit_events if event.lap <= lap
        ],
    }
    if player_ledger is not None:
        state["tyre_temperatures_c"] = {
            "player": player_ledger.tyre_temperature_after_c,
        }
    if observed_weather is not None:
        # Weather is accepted only as an explicit observation from race control.
        for key in ("weather_now", "track_condition", "rain_observed"):
            if key in observed_weather:
                state[key] = observed_weather[key]
    return state


def build_race_signals_v259(
    result: RaceResultV91,
    lap: int,
    *,
    observed_weather_change: Mapping[str, Any] | None = None,
) -> tuple[RaceSignalV258, ...]:
    """Create alerts only for confirmed, recorded changes in the race result."""
    current = _rows_for_lap(result, lap)
    signals: list[RaceSignalV258] = []

    current_ledger = [row for row in result.physics_ledger if row.lap == lap]
    previous_ledger = [row for row in result.physics_ledger if row.lap == lap - 1]
    if current_ledger:
        active_now = any(row.safety_car for row in current_ledger)
        active_before = any(row.safety_car for row in previous_ledger)
        if active_now and not active_before:
            signals.append(RaceSignalV258(
                f"sc-deployed-lap-{lap}", lap, "SAFETY_CAR",
                "Safety Car déployée.", 100, True,
                {"status": "deployed", "lap": lap},
            ))
        elif active_before and not active_now:
            signals.append(RaceSignalV258(
                f"sc-withdrawn-lap-{lap}", lap, "SAFETY_CAR",
                "La Safety Car est rentrée.", 95, True,
                {"status": "withdrawn", "lap": lap},
            ))

    pit_events = [event for event in result.pit_events if event.lap == lap]
    for event in pit_events:
        signals.append(RaceSignalV258(
            f"rival-pit-{event.car_id}-lap-{lap}", lap, "RIVAL_PIT_STOP",
            f"{event.driver} rentre aux stands.",
            65, False,
            {"driver": event.driver, "team": event.team,
             "compound_fitted": event.compound_fitted,
             "stop_number": event.stop_number},
        ))

    # Position changes are considered confirmed only for cars on the same
    # completed lap and only when neither car pitted on this lap. This avoids
    # presenting pit-cycle reshuffles or lapping as overtakes.
    if lap > 1:
        previous = _rows_for_lap(result, lap - 1)
        before = {row.car_id: row for row in previous}
        after = {row.car_id: row for row in current}
        pitted = {event.car_id for event in pit_events}
        for car_id, row in after.items():
            old = before.get(car_id)
            if old is None or car_id in pitted or old.completed_laps != row.completed_laps:
                continue
            if row.position < old.position:
                signals.append(RaceSignalV258(
                    f"position-gain-{car_id}-lap-{lap}", lap,
                    "OVERTAKE_CONFIRMED",
                    f"{row.driver} gagne une position en piste.",
                    75, False,
                    {"driver": row.driver, "from_position": old.position,
                     "to_position": row.position, "lap": lap},
                ))

    if observed_weather_change:
        description = observed_weather_change.get("message")
        if not isinstance(description, str) or not description.strip():
            raise ValueError("Observed weather change needs a factual message")
        signals.append(RaceSignalV258(
            f"weather-change-lap-{lap}", lap, "WEATHER_CHANGE",
            description, 80, True, dict(observed_weather_change),
        ))
    return tuple(signals)


def build_player_race_interaction_v259(
    result: RaceResultV91,
    lap: int,
    player_car_id: str,
    *,
    already_shown_event_ids=(),
    observed_weather: Mapping[str, Any] | None = None,
    observed_weather_change: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Single API-ready snapshot for the player's engineer and next event flash."""
    state = build_engineer_observation_v259(
        result, lap, player_car_id, observed_weather=observed_weather,
    )
    signals = build_race_signals_v259(
        result, lap, observed_weather_change=observed_weather_change,
    )
    flash = select_next_flash_v258(signals, lap, already_shown_event_ids)
    return {
        "lap": lap,
        "player_car_id": player_car_id,
        "engineer_state": state,
        "engineer_topics": {
            topic: answer_engineer_question_v258(topic, state)
            for topic in ("RIVALS", "WEATHER", "TYRES", "STRATEGY", "PIT_TIMING")
        },
        "race_signals": [
            {
                "event_id": signal.event_id, "kind": signal.kind,
                "message": signal.message, "priority": signal.priority,
                "requires_decision": signal.requires_decision,
                "facts": dict(signal.facts),
            }
            for signal in signals
        ],
        "next_flash": None if flash is None else {
            "event_id": flash.event_id, "kind": flash.kind,
            "message": flash.message, "requires_decision": flash.requires_decision,
            "facts": dict(flash.facts),
        },
        "future_information_used": False,
        "hidden_optima_accessed": False,
        "wet_race_enabled": False,
    }


__all__ = [
    "build_engineer_observation_v259", "build_race_signals_v259",
    "build_player_race_interaction_v259",
]
