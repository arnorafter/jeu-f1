"""V293 — bind deterministic procedural dry weather into V117 season plans.

V91 currently rejects non-zero rain intensity. Until wet tyre physics is
implemented and validated, this adapter deliberately generates dry-only
timelines. It fills only missing ambient temperatures and preserves explicit
player inputs, V273 seeds, pit plans, setup and sporting rules.
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V119.f1_season_launcher_v119 import launch_season_v119
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V273.f1_season_seed_generator_v273 import generate_season_seeds_v273
from V292.procedural_race_weather_v292 import generate_race_weather_v292

VERSION = "V293"


class SeasonWeatherBindingError(ValueError):
    """Invalid season payload or unsupported weather integration mode."""


def _round_seeds(payload: dict[str, Any], rounds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    explicit: dict[str, int] = {}
    for row in rounds:
        if "seed" in row:
            seed = row["seed"]
            if type(seed) is not int:
                raise SeasonWeatherBindingError(
                    f"V293 {row.get('gp')} seed must be an integer"
                )
            explicit[row["gp"]] = seed
    missing = [row["gp"] for row in rounds if "seed" not in row]
    if not missing:
        return rounds
    season_name = payload.get("season_name")
    if not isinstance(season_name, str) or not season_name.strip():
        raise SeasonWeatherBindingError(
            "V293 missing seeds require season_name or an explicit seed for every Grand Prix"
        )
    generated = generate_season_seeds_v273({
        "schema_version": 1,
        "season_name": season_name,
        "seeds": explicit,
    })
    by_gp = {row["gp"]: row["seed"] for row in generated["seeds"]}
    for row in rounds:
        row["seed"] = by_gp[row["gp"]]
    return rounds


def build_season_plans_v293(payload: Any) -> dict[str, Any]:
    """Build the normal V117 plans, generating dry weather only where absent.

    The returned weather report preserves the complete dry lap timeline for
    later wet-physics integration. V91 receives its existing static Weather
    contract; no rain, tyre-window decision, lap-time delta or wear is invented.
    """
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise SeasonWeatherBindingError("V293 requires a V117 schema_version=1 object")
    prepared = deepcopy(payload)
    raw_rounds = prepared.get("rounds")
    if not isinstance(raw_rounds, list) or len(raw_rounds) != 18:
        raise SeasonWeatherBindingError("V293 requires exactly 18 Grand Prix rounds")
    rounds: list[dict[str, Any]] = []
    for expected_gp, raw in zip(OFFICIAL_GPS, raw_rounds):
        if not isinstance(raw, dict) or raw.get("gp") != expected_gp:
            raise SeasonWeatherBindingError(
                f"V293 calendar order mismatch; expected {expected_gp!r}"
            )
        rounds.append(dict(raw))
    rounds = _round_seeds(prepared, rounds)

    weather_by_gp: dict[str, dict[str, Any]] = {}
    for row in rounds:
        gp = row["gp"]
        laps = row.get("race_laps", get_official_race_distance_v272(gp)["race_laps"])
        if type(laps) is not int or not 3 <= laps <= 200:
            raise SeasonWeatherBindingError(
                f"V293 {gp} race_laps must be an integer from 3 to 200"
            )
        has_air = row.get("air_temp_c") is not None
        has_track = row.get("track_temp_c") is not None
        if has_air and has_track:
            weather_by_gp[gp] = {
                "source": "explicit_player_input",
                "generated": False,
                "seed": row["seed"],
                "timeline": None,
                "engine_weather_mode": "existing_static_explicit_weather",
            }
            continue

        timeline = generate_race_weather_v292(
            gp, laps, row["seed"], rain_override=False
        )
        first_lap = timeline["timeline"][0]
        if not has_air:
            row["air_temp_c"] = first_lap["air_temp_c"]
        if not has_track:
            row["track_temp_c"] = first_lap["track_temp_c"]
        weather_by_gp[gp] = {
            "source": "V292_procedural_game_weather",
            "generated": True,
            "seed": row["seed"],
            "filled_fields": [
                field for field, present in (
                    ("air_temp_c", has_air), ("track_temp_c", has_track)
                ) if not present
            ],
            "timeline": timeline,
            "engine_weather_mode": "dry_only_static_first_lap_baseline",
        }

    prepared["rounds"] = rounds
    plans = build_season_plans_v117(prepared)
    return {
        "version": VERSION,
        "plans": plans,
        "prepared_payload": prepared,
        "weather_report": {
            "version": VERSION,
            "generator_version": "V292",
            "grand_prix_count": len(plans),
            "generated_grand_prix_count": sum(
                1 for item in weather_by_gp.values() if item["generated"]
            ),
            "explicit_grand_prix_count": sum(
                1 for item in weather_by_gp.values() if not item["generated"]
            ),
            "weather_by_gp": weather_by_gp,
            "wet_race_physics_integrated": False,
            "tyre_windows_changed": False,
            "lap_time_delta_calculated": False,
            "tyre_wear_delta_calculated": False,
            "limitations": (
                "V91 accepts only dry weather. Generated timelines are dry-only; "
                "the first-lap temperatures fill its existing static Weather input. "
                "Per-lap rain and wet-tyre effects remain disabled until a separately "
                "validated wet-physics engine is available."
            ),
        },
    }


def launch_season_v293(
    payload: Any,
    destination: str | Path,
    *,
    opponent_tyre_strategy_provider=None,
    plan_adjuster=None,
) -> dict[str, Any]:
    """Launch the complete V119 season with V293-filled weather inputs.

    V119 remains the actual season executor (AI, fuel, tyre strategy, 18-GP
    simulation and export). V293 adds its weather provenance/timelines to the
    newly created dashboard after a successful launch.
    """
    prepared = build_season_plans_v293(payload)
    result = launch_season_v119(
        prepared["prepared_payload"],
        destination,
        opponent_tyre_strategy_provider=opponent_tyre_strategy_provider,
        plan_adjuster=plan_adjuster,
    )
    weather_report = prepared["weather_report"]
    dashboard = dict(result["dashboard"])
    dashboard["procedural_weather"] = weather_report
    target = Path(destination)
    target.write_text(
        json.dumps(dashboard, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    result["dashboard"] = dashboard
    result["procedural_weather"] = weather_report
    return result


__all__ = ["VERSION", "SeasonWeatherBindingError", "build_season_plans_v293", "launch_season_v293"]
