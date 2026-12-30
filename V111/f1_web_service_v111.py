"""V111 — small, dependency-free HTTPS-ready web host for the F1 PWA.

Serves the existing V105 interface and a read-only JSON endpoint for the
latest V104 season export. It never fabricates sample championship data.
"""
from __future__ import annotations

import json
import math
import os
import sys
import zipfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RUNTIME_ROOT = ROOT / "runtime"
if RUNTIME_ROOT.is_dir() and str(RUNTIME_ROOT) not in sys.path:
    sys.path.insert(0, str(RUNTIME_ROOT))
from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114, validate_new_game_draft_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V293.season_weather_binding_v293 import launch_season_v293

WEB_ROOT = ROOT / "V105"
SEASON_FILE = Path(os.environ.get("F1_SEASON_FILE", str(ROOT / "V111" / "data" / "season.json")))
NEW_GAME_FILE = ROOT / "V113" / "new_game.html"


def validate_dashboard(payload: object) -> dict:
    """Reject malformed or non-finite dashboard data before it reaches the UI."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("Unsupported dashboard schema")

    rounds = payload.get("rounds")
    drivers = payload.get("driver_championship")
    teams = payload.get("team_championship")
    order = payload.get("grand_prix_order")
    if not all(isinstance(value, list) for value in (rounds, drivers, teams, order)):
        raise ValueError("Incomplete dashboard structure")
    if len(drivers) != 18 or len(teams) != 6 or len(rounds) != len(order):
        raise ValueError("Dashboard roster or round count is inconsistent")
    if payload.get("completed_grands_prix") != len(rounds):
        raise ValueError("Dashboard completed round count is inconsistent")

    for index, item in enumerate(rounds):
        if not isinstance(item, dict):
            raise ValueError(f"Round {index + 1} must be an object")
        classification = item.get("classification")
        if not isinstance(classification, list) or len(classification) != 18:
            raise ValueError(f"Round {index + 1} must contain 18 classified cars")
        for row in classification:
            if not isinstance(row, dict):
                raise ValueError(f"Round {index + 1} contains a malformed classification row")
            elapsed = row.get("elapsed_s")
            if isinstance(elapsed, bool) or not isinstance(elapsed, (int, float)) or not math.isfinite(elapsed):
                raise ValueError(f"Round {index + 1} contains a non-finite elapsed time")
        laps = item.get("safety_car_laps")
        transitions = item.get("safety_car_transitions")
        if not isinstance(laps, list) or any(type(lap) is not int or lap < 0 for lap in laps):
            raise ValueError(f"Round {index + 1} has invalid Safety Car laps")
        if not isinstance(transitions, list) or any(not isinstance(event, dict) for event in transitions):
            raise ValueError(f"Round {index + 1} has invalid Safety Car transitions")

    if any(not isinstance(row, dict) for row in drivers + teams):
        raise ValueError("Championship rows must be objects")
    totals = payload.get("points_totals")
    if not isinstance(totals, dict):
        raise ValueError("Missing points totals")
    try:
        driver_points, team_points = float(totals["drivers"]), float(totals["teams"])
    except (KeyError, TypeError, ValueError, OverflowError):
        raise ValueError("Invalid points totals") from None
    if not math.isfinite(driver_points) or not math.isfinite(team_points):
        raise ValueError("Non-finite points totals")
    if abs(driver_points - team_points) > 0.000001:
        raise ValueError("Driver and constructor points totals differ")
    weather_by_gp = payload.get("weather_by_gp")
    weather_integration = payload.get("weather_integration")
    if weather_by_gp is not None or weather_integration is not None:
        if not isinstance(weather_by_gp, dict) or not isinstance(weather_integration, dict):
            raise ValueError("Weather dashboard metadata must be supplied together")
        if weather_integration.get("version") != "V296" or weather_integration.get("weather_generator") != "V292":
            raise ValueError("Unsupported weather dashboard provenance")
        if weather_integration.get("deterministic") is not True:
            raise ValueError("Weather dashboard must be deterministic")
        if set(weather_by_gp) != set(order):
            raise ValueError("Weather report must cover exactly the dashboard Grand Prix")
        for gp in order:
            report = weather_by_gp[gp]
            if not isinstance(report, dict) or report.get("version") != "V292" or report.get("deterministic") is not True:
                raise ValueError(f"{gp}: invalid V292 weather report")
            timeline = report.get("timeline")
            if not isinstance(timeline, list) or not timeline:
                raise ValueError(f"{gp}: weather timeline is missing")
            if any(not isinstance(row, dict) for row in timeline):
                raise ValueError(f"{gp}: malformed weather timeline row")
            for lap_number, row in enumerate(timeline, start=1):
                if row.get("lap") != lap_number or row.get("condition") not in {"DRY", "TRANSITION", "INTERMEDIATE", "WET"}:
                    raise ValueError(f"{gp}: invalid weather lap sequence or condition")
                if row.get("rainfall") not in {"RAIN", "NONE"}:
                    raise ValueError(f"{gp}: invalid rainfall marker")
                for field in ("air_temp_c", "track_temp_c", "humidity_pct", "wind_kph", "track_wetness"):
                    value = row.get(field)
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                        raise ValueError(f"{gp}: invalid weather field {field}")
                if not 0 <= row["track_wetness"] <= 100 or not 0 <= row["humidity_pct"] <= 100 or row["wind_kph"] < 0:
                    raise ValueError(f"{gp}: weather field outside supported range")
            rain_by_lap = report.get("rain_by_lap")
            if not isinstance(rain_by_lap, dict):
                raise ValueError(f"{gp}: rain_by_lap must be an object")
            for lap, intensity in rain_by_lap.items():
                if not str(lap).isdigit() or isinstance(intensity, bool) or not isinstance(intensity, (int, float)) or not math.isfinite(intensity) or not 0 <= intensity <= 1:
                    raise ValueError(f"{gp}: invalid rain intensity schedule")

    return payload


class F1Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def _json(self, status: int, data: object) -> None:
        body = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = urlparse(self.path).path
        if path.startswith("/api/race/session"):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 1048576:
                    return self._json(413, {"error": "invalid_request_size"})
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("Race API payload must be a JSON object")
                from V261.live_race_session_v261 import (
                    ask_race_engineer_v261, queue_player_command_v261,
                    start_live_race_v261,
                )
                parts = path.strip("/").split("/")
                if path == "/api/race/session":
                    result = start_live_race_v261(
                        payload.get("payload"), payload.get("gp"),
                        payload.get("player_driver"),
                        tick_seconds=payload.get("tick_seconds", 4.0),
                    )
                elif len(parts) == 5 and parts[:3] == ["api", "race", "session"] and parts[4] == "command":
                    result = queue_player_command_v261(parts[3], payload)
                elif len(parts) == 5 and parts[:3] == ["api", "race", "session"] and parts[4] == "engineer":
                    result = ask_race_engineer_v261(parts[3], payload.get("topic"))
                else:
                    return self._json(404, {"error": "not_found"})
            except KeyError as error:
                return self._json(404, {"error": "unknown_race_session", "message": str(error)})
            except RuntimeError as error:
                return self._json(409, {"error": "race_conflict", "message": str(error)})
            except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
                return self._json(400, {"error": "invalid_race_request", "message": str(error)})
            return self._json(200, result)
        if path not in ("/api/new-game/seeds", "/api/new-game/validate", "/api/new-game/validate-engine-inputs", "/api/new-game/validate-dynamic-season-inputs", "/api/new-game/free-practice/plan", "/api/new-game/ai-practice/plan", "/api/new-game/tyre-window", "/api/new-game/validate-tyre-strategies", "/api/new-game/run-season", "/api/new-game/run-rain-season"):
            return self._json(404, {"error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 65536:
                return self._json(413, {"error": "invalid_request_size"})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if path in ("/api/new-game/run-season", "/api/new-game/run-rain-season") and not isinstance(payload, dict):
                raise ValueError("Season launch requires a JSON object payload")
            if path == "/api/new-game/seeds":
                from V273.f1_season_seed_generator_v273 import generate_season_seeds_v273
                result = generate_season_seeds_v273(payload)
            elif path == "/api/new-game/validate":
                result = validate_new_game_draft_v114(payload)
                from V246.practice_race_setup_bridge_v246 import attach_practice_race_setup_status_v246
                result = attach_practice_race_setup_status_v246(result)
            elif path == "/api/new-game/validate-engine-inputs":
                from V119.f1_season_launcher_v119 import prepare_season_plans_v119
                tyre_provider = None
                difficulty_report = None
                if "player_tyre_strategies_by_gp" in payload:
                    from V288.opponent_tyre_difficulty_v288 import build_opponent_tyre_strategy_provider_v288
                    tyre_provider, difficulty_report = build_opponent_tyre_strategy_provider_v288(
                        payload.get("player_team"),
                        payload.get("opponent_ai_difficulty", "adaptive"),
                    )
                plans, preparation = prepare_season_plans_v119(
                    payload, opponent_tyre_strategy_provider=tyre_provider
                )
                result = {
                    "status": "validated_not_started",
                    "ready_for_simulation": False,
                    "engine_plans_ready": True,
                    "strategy_binding_complete": True,
                    "strategy_scope": "dry_slicks_only",
                    "simulation_started": False,
                    "driver_count": len(plans[0].cars),
                    "grand_prix_count": len(plans),
                    "grand_prix_order": [plan.gp for plan in plans],
                    "tyre_strategy": preparation["tyre_strategy"],
                    "tyre_policy": (
                        "V288 public-roster-adaptive difficulty wrapper over V287; no player setup, "
                        "race-result, weather, wear or hidden-optimum access"
                        if difficulty_report else "No player tyre-strategy payload supplied; no rival tyre policy invoked"
                    ),
                    "fuel_calculated_driver_count": preparation["fuel_calculated_driver_count"],
                    "fuel_rule": preparation["fuel_rule"],
                    "message": "All 18 dry-slick race plans and 324 tyre decisions passed validation. Other championship dependencies remain subject to the full readiness gate; no simulation was started.",
                }
                if difficulty_report is not None:
                    result["opponent_ai_difficulty"] = difficulty_report
                from V246.practice_race_setup_bridge_v246 import attach_practice_race_setup_status_v246
                result = attach_practice_race_setup_status_v246(result)
            elif path == "/api/new-game/free-practice/plan":
                if not isinstance(payload, dict) or payload.get("schema_version") != 1:
                    raise ValueError("Unsupported free-practice plan schema")
                from V236.free_practice_planner_v236 import build_free_practice_report_v236
                result = build_free_practice_report_v236(
                    payload.get("programs"),
                    payload.get("teammate_parameters", []),
                )
                from V246.practice_race_setup_bridge_v246 import attach_practice_race_setup_status_v246
                result = attach_practice_race_setup_status_v246(result)
            elif path == "/api/new-game/ai-practice/plan":
                if not isinstance(payload, dict) or payload.get("schema_version") != 1:
                    raise ValueError("Unsupported opponent practice plan schema")
                from V254.ai_free_practice_agent_v254 import build_opponent_practice_plan_v254
                result = build_opponent_practice_plan_v254(
                    payload.get("gp"), payload.get("player_team"),
                    season=payload.get("season", 2027), seed=payload.get("seed", 20261226),
                )
            elif path == "/api/new-game/tyre-window":
                if not isinstance(payload, dict) or payload.get("schema_version") != 1:
                    raise ValueError("Unsupported wet tyre window schema")
                from V255.wet_tyre_windows_v255 import (
                    assess_tyre_windows_by_portion_v255, expand_segment_wetness_v255,
                )
                gp = payload.get("gp")
                if "wetness_by_portion" in payload:
                    wetness = payload.get("wetness_by_portion")
                elif "wetness_by_segment" in payload:
                    wetness = expand_segment_wetness_v255(gp, payload.get("wetness_by_segment"))
                else:
                    raise ValueError("Provide wetness_by_portion or wetness_by_segment")
                result = assess_tyre_windows_by_portion_v255(gp, wetness)
            elif path == "/api/new-game/validate-tyre-strategies":
                if not isinstance(payload, dict) or payload.get("schema_version") != 1:
                    raise ValueError("Unsupported player tyre strategy schema")
                from V285.player_tyre_strategy_draft_v285 import validate_player_tyre_strategies_v285
                result = validate_player_tyre_strategies_v285(
                    payload.get("player_team"),
                    payload.get("player_tyre_strategies_by_gp"),
                )
            elif path == "/api/new-game/validate-dynamic-season-inputs":
                from V128.f1_dynamic_season_bridge_v128 import prepare_dynamic_season_inputs_v128
                prepared = prepare_dynamic_season_inputs_v128(payload)
                result = {
                    "status": "validated_dynamic_policy_binding_required",
                    "ready_for_policy_binding": True,
                    "ready_for_simulation": False,
                    "simulation_started": False,
                    "dynamic_safety_car_required": True,
                    "fixed_safety_car_schedules_allowed": False,
                    "incident_source_required": True,
                    "safety_car_policy_required": True,
                    "driver_count": prepared.driver_count,
                    "grand_prix_count": len(prepared.rounds),
                    "grand_prix_order": list(prepared.grand_prix_order),
                    "message": (
                        "All 18 race plans passed V128 validation. Explicit production "
                        "incident and Safety Car policies are still required; no simulation started."
                    ),
                }
            else:
                from V118.f1_new_game_readiness_v118 import build_new_game_readiness_v118
                readiness = build_new_game_readiness_v118()
                if not readiness["ready_for_simulation"]:
                    return self._json(423, {
                        "error": "season_not_ready",
                        "missing_categories": readiness["missing_categories"],
                        "partial_categories": readiness["partial_categories"],
                        "message": readiness["message"],
                    })
                from V119.f1_season_launcher_v119 import launch_season_v119
                tyre_provider = None
                difficulty_report = None
                plan_adjuster = None
                adaptation_reports = None
                if "player_tyre_strategies_by_gp" in payload:
                    from V288.opponent_tyre_difficulty_v288 import build_opponent_tyre_strategy_provider_v288
                    tyre_provider, difficulty_report = build_opponent_tyre_strategy_provider_v288(
                        payload.get("player_team"),
                        payload.get("opponent_ai_difficulty", "adaptive"),
                    )
                    from V289.observed_results_opponent_adaptation_v289 import build_observed_results_plan_adjuster_v289
                    plan_adjuster, adaptation_reports = build_observed_results_plan_adjuster_v289(
                        payload.get("player_team"),
                        tyre_provider,
                        seed=payload.get("opponent_tyre_strategy_seed", payload.get("opponent_ai_seed", 20261228)),
                    )
                if path == "/api/new-game/run-rain-season":
                    from V321.rain_season_launch_v321 import launch_rain_season_v321
                    if "rain_intensity" not in payload:
                        raise ValueError("Rain-enabled launch requires an explicit rain_intensity from 0 to 1")
                    launched_rain = launch_rain_season_v321(
                        payload, SEASON_FILE,
                        rain_intensity=payload.get("rain_intensity"),
                        rain_override=payload.get("rain_override"),
                        opponent_tyre_strategy_provider=tyre_provider,
                        plan_adjuster=plan_adjuster,
                    )
                    result = {
                        "status": "completed",
                        "simulation_started": True,
                        "completed_grands_prix": launched_rain.published.season.completed_grands_prix,
                        "driver_count": len(launched_rain.published.season.championship.drivers),
                        "grand_prix_order": list(launched_rain.published.season.grand_prix_order),
                        "dashboard_file": str(launched_rain.published.dashboard_path),
                        "weather_integration": launched_rain.published.dashboard["weather_integration"],
                        "rain_intensity": launched_rain.rain_intensity,
                        "rain_override": launched_rain.rain_override,
                        "opponent_ai": launched_rain.preparation["opponent_ai"],
                        "tyre_strategy": launched_rain.preparation["tyre_strategy"],
                        "message": "The V119-prepared 18-GP rainy season has been simulated and published.",
                    }
                else:
                    launched = launch_season_v293(
                        payload, SEASON_FILE,
                        opponent_tyre_strategy_provider=tyre_provider,
                        plan_adjuster=plan_adjuster,
                    )
                    result = {key: launched[key] for key in (
                        "status", "simulation_started", "completed_grands_prix",
                        "driver_count", "grand_prix_order", "opponent_ai", "tyre_strategy", "message"
                    )}
                    result["procedural_weather"] = {
                        "version": launched["procedural_weather"]["version"],
                        "generator_version": launched["procedural_weather"]["generator_version"],
                        "grand_prix_count": launched["procedural_weather"]["grand_prix_count"],
                        "generated_grand_prix_count": launched["procedural_weather"]["generated_grand_prix_count"],
                        "explicit_grand_prix_count": launched["procedural_weather"]["explicit_grand_prix_count"],
                        "wet_race_physics_integrated": launched["procedural_weather"]["wet_race_physics_integrated"],
                    }
                if difficulty_report is not None:
                    result["opponent_ai_difficulty"] = difficulty_report
                if adaptation_reports is not None:
                    result["opponent_ai_adaptation"] = {
                        "version": "V289",
                        "round_reports": adaptation_reports,
                        "adapted_round_count": sum(
                            item.get("status") == "adapted_from_completed_results"
                            for item in adaptation_reports
                        ),
                        "first_round_uses_no_prior_results": bool(
                            adaptation_reports
                            and adaptation_reports[0].get("status") == "no_prior_completed_results"
                        ),
                        "future_results_used": False,
                    }
        except FileExistsError as error:
            return self._json(409, {"error": "season_already_published", "message": str(error)})
        except (UnicodeDecodeError, json.JSONDecodeError, TypeError, KeyError, ValueError) as error:
            error_code = "invalid_new_game_draft" if path == "/api/new-game/validate" else "invalid_new_game_input"
            return self._json(400, {"error": error_code, "message": str(error)})
        except (OSError, zipfile.BadZipFile) as error:
            return self._json(503, {"error": "engine_inputs_unavailable", "message": str(error)})
        return self._json(200, result)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/race":
            race_file = ROOT / "V261" / "race.html"
            if not race_file.is_file():
                return self._json(503, {"error": "race_screen_unavailable"})
            body = race_file.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/api/race/session/"):
            session_id = path.rsplit("/", 1)[-1]
            try:
                from V261.live_race_session_v261 import get_live_race_v261
                return self._json(200, get_live_race_v261(session_id))
            except KeyError as error:
                return self._json(404, {"error": "unknown_race_session", "message": str(error)})
        if path == "/new-game":
            if not NEW_GAME_FILE.is_file():
                return self._json(503, {"error": "configuration_screen_unavailable"})
            body = NEW_GAME_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/new-game/input-manifest":
            try:
                from V264.f1_v117_input_manifest_v264 import build_v117_input_manifest_v264
                return self._json(200, build_v117_input_manifest_v264())
            except (OSError, TypeError, ValueError) as error:
                return self._json(503, {"error": "v117_input_manifest_unavailable", "message": str(error)})
        if path == "/api/new-game/race-reference":
            try:
                from V123.f1_historical_race_reference_v123 import load_race_reference_v123
                report = load_race_reference_v123()
                gp = parse_qs(urlparse(self.path).query).get("gp", [None])[0]
                references = report.get("grand_prix", [])
                if gp:
                    match = next((item for item in references if item.get("gp") == gp), None)
                    if match is None:
                        return self._json(404, {"error": "unknown_grand_prix", "gp": gp})
                    return self._json(200, {
                        "source": report.get("source"),
                        "source_year": report.get("source_year"),
                        "usage_policy": report.get("usage_policy"),
                        "reference": match,
                    })
                return self._json(200, {
                    "source": report.get("source"),
                    "source_year": report.get("source_year"),
                    "race_session_count": report.get("race_session_count", 0),
                    "game_gp_count": report.get("game_gp_count", len(references)),
                    "matched_gp_count": report.get("matched_gp_count", 0),
                    "unmatched_gps": report.get("unmatched_gps", []),
                    "session_filter": report.get("session_filter"),
                    "usage_policy": report.get("usage_policy"),
                    "references": references,
                })
            except (OSError, ValueError, json.JSONDecodeError, zipfile.BadZipFile) as error:
                return self._json(503, {"error": "historical_race_reference_unavailable", "message": str(error)})
        if path == "/api/new-game/legacy-reference":
            try:
                from V126.legacy_reference_inventory_v126 import load_legacy_reference_inventory_v126
                inventory = load_legacy_reference_inventory_v126()
                legacy = inventory["legacy_qualifying"]
                records = legacy["records"]
                references = []
                for gp, season in (("Hockenheim", 2019), ("Nürburgring", 2020)):
                    rows = [row for row in records if row.get("Circuit") == gp]
                    timed = [row for row in rows if isinstance(row.get("Temps s"), (int, float))]
                    pole = min(timed, key=lambda row: row["Temps s"]) if timed else None
                    references.append({
                        "gp": gp,
                        "season": season,
                        "reference_type": "qualifying_only",
                        "qualifying_record_count": len(rows),
                        "timed_record_count": len(timed),
                        "pole_driver": pole.get("Pilote") if pole else None,
                        "pole_team": pole.get("Équipe réelle") if pole else None,
                        "pole_lap_s": pole.get("Temps s") if pole else None,
                        "source": legacy.get("source_attribution"),
                        "data_limit": legacy.get("data_limit"),
                    })
                gp = parse_qs(urlparse(self.path).query).get("gp", [None])[0]
                if gp:
                    match = next((item for item in references if item["gp"] == gp), None)
                    if match is None:
                        return self._json(404, {"error": "unknown_grand_prix", "gp": gp})
                    references = [match]

                monaco = inventory["monaco_2024"]
                ref_a = monaco["reference_a"]["records"]
                qualifying_a = [row for row in ref_a if row.get("Seance") == "Q"
                                and isinstance(row.get("Temps_s"), (int, float))]
                ref_b = monaco["reference_b"]
                team_q = ref_b["team_qualifying"]
                team_race = ref_b["team_race_pace"]
                best_a = min(qualifying_a, key=lambda row: row["Temps_s"]) if qualifying_a else None
                best_team_q = min(team_q, key=lambda row: row["Q_team_s"]) if team_q else None
                best_team_race = min(team_race, key=lambda row: row["Rythme_median_s"]) if team_race else None
                return self._json(200, {
                    "source_workbook": legacy.get("source_workbook"),
                    "source_attribution": legacy.get("source_attribution"),
                    "historical_record_count": len(records),
                    "timed_lap_count": sum(isinstance(row.get("Temps s"), (int, float)) for row in records),
                    "missing_lap_time_count": sum(row.get("Temps s") is None for row in records),
                    "data_limit": legacy.get("data_limit"),
                    "references": references,
                    "monaco": {
                        "season": 2024,
                        "status": monaco.get("approved_calendar_status"),
                        "view_count": 2,
                        "independent_sources": False,
                        "reference_a": {
                            "source_workbook": monaco["reference_a"].get("source_workbook"),
                            "qualifying_record_count": len(qualifying_a),
                            "race_record_count": sum(row.get("Seance") == "R" for row in ref_a),
                            "best_qualifying_driver": best_a.get("Pilote") if best_a else None,
                            "best_qualifying_lap_s": best_a.get("Temps_s") if best_a else None,
                        },
                        "reference_b": {
                            "source_workbook": monaco["reference_b"].get("source_workbook"),
                            "team_qualifying_count": len(team_q),
                            "team_race_pace_count": len(team_race),
                            "best_team_qualifying": best_team_q.get("Equipe") if best_team_q else None,
                            "best_team_qualifying_lap_s": best_team_q.get("Q_team_s") if best_team_q else None,
                            "best_team_race_pace": best_team_race.get("Equipe") if best_team_race else None,
                            "best_team_race_median_s": best_team_race.get("Rythme_median_s") if best_team_race else None,
                        },
                    },
                    "usage_policy": "read_only_reference_only_no_calendar_or_physics_changes",
                })
            except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
                return self._json(503, {"error": "legacy_reference_unavailable", "message": str(error)})
        if path == "/api/new-game/portion-alignment-multi-audit":
            try:
                from V136.f1_multi_circuit_portion_alignment_audit_v136 import build_multi_circuit_portion_alignment_audit_v136
                return self._json(200, build_multi_circuit_portion_alignment_audit_v136())
            except (OSError, ValueError, KeyError, TypeError) as error:
                return self._json(503, {"error": "multi_circuit_alignment_audit_unavailable", "message": str(error)})
        if path == "/api/new-game/portion-alignment-pilot":
            try:
                from V135.f1_cota_portion_alignment_pilot_v135 import build_cota_portion_alignment_pilot_v135
                return self._json(200, build_cota_portion_alignment_pilot_v135())
            except (OSError, ValueError, KeyError, TypeError) as error:
                return self._json(503, {"error": "portion_alignment_pilot_unavailable", "message": str(error)})
        if path == "/api/new-game/calibration-evidence":
            try:
                from V134.f1_calibration_evidence_audit_v134 import build_calibration_evidence_audit_v134
                return self._json(200, build_calibration_evidence_audit_v134())
            except (OSError, ValueError, KeyError, TypeError) as error:
                return self._json(503, {"error": "calibration_evidence_unavailable", "message": str(error)})
        if path == "/api/new-game/base-chrono-detailed":
            try:
                from V133.f1_detailed_chrono_api_v133 import build_detailed_base_chrono_api_payload_v133
                query = parse_qs(urlparse(self.path).query)
                gp = query.get("gp", [None])[0]
                team = query.get("team", [None])[0]
                return self._json(200, build_detailed_base_chrono_api_payload_v133(gp=gp, team=team))
            except ValueError as error:
                message = str(error)
                status = 404 if ("No 2024 qualifying anchor" in message or "Unknown Grand Prix" in message) else 400
                return self._json(status, {"error": "invalid_detailed_base_chrono_request", "message": message})
            except (OSError, json.JSONDecodeError, KeyError, ValueError) as error:
                return self._json(503, {"error": "detailed_base_chrono_unavailable", "message": str(error)})
        if path == "/api/new-game/base-chrono":
            try:
                from V131.f1_base_chrono_api_v131 import build_base_chrono_api_payload_v131
                query = parse_qs(urlparse(self.path).query)
                gp = query.get("gp", [None])[0]
                team = query.get("team", [None])[0]
                return self._json(200, build_base_chrono_api_payload_v131(gp=gp, team=team))
            except ValueError as error:
                message = str(error)
                status = 404 if ("No 2024 qualifying anchor" in message or "Unknown Grand Prix" in message) else 400
                return self._json(status, {"error": "invalid_base_chrono_request", "message": message})
            except (OSError, json.JSONDecodeError, KeyError) as error:
                return self._json(503, {"error": "base_chrono_unavailable", "message": str(error)})
        if path == "/api/new-game/car-potential":
            try:
                from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120, get_team_car_potential_v120
                team = parse_qs(urlparse(self.path).query).get("team", [None])[0]
                rows = get_team_car_potential_v120(team) if team else build_car_potential_matrix_v120()
                return self._json(200, {
                    "scope": "static_engine_and_chassis_only",
                    "sign_convention": "positive_is_time_gained_negative_is_time_lost",
                    "team": team,
                    "cell_count": len(rows),
                    "results": list(rows),
                })
            except ValueError as error:
                return self._json(400, {"error": "invalid_car_potential_request", "message": str(error)})
            except (OSError, json.JSONDecodeError) as error:
                return self._json(503, {"error": "car_potential_unavailable", "message": str(error)})
        if path == "/api/new-game/source-audit":
            try:
                from V129.f1_source_evidence_audit_v129 import build_source_evidence_audit_v129
                from V132.f1_detailed_portion_chrono_v132 import (
                    build_detailed_base_chrono_matrix_v132, load_detailed_portion_geometry_v132
                )
                from V134.f1_calibration_evidence_audit_v134 import build_calibration_evidence_audit_v134
                from V135.f1_cota_portion_alignment_pilot_v135 import build_cota_portion_alignment_pilot_v135
                from V136.f1_multi_circuit_portion_alignment_audit_v136 import build_multi_circuit_portion_alignment_audit_v136
                report = build_source_evidence_audit_v129()
                geometry = load_detailed_portion_geometry_v132()
                detailed_bases = build_detailed_base_chrono_matrix_v132()
                report["portion_geometry"]["portion_count"] = geometry["portion_count"]
                report["portion_geometry"]["source_workbook"] = geometry["source_workbook"]
                report["portion_geometry"]["source_status"] = "imported_and_used_by_v132_with_quality_caveats"
                report["base_chrono"].update({
                    "generator_version": "V132",
                    "anchored_circuit_count": len(detailed_bases),
                    "portion_count": geometry["portion_count"],
                    "segment_speed_reference_status": "provisional_v0_gps_category_means",
                    "status": "detailed_portion_chrono_with_provisional_category_speeds",
                })
                for item in report["categories"]:
                    if item["key"] == "base_pace":
                        item["source"] = "Géométrie détaillée 1 350 portions / V132 / ancres de qualification officielles / V120"
                        item["detail"] = ("V132 calcule les temps des 18 circuits à partir des longueurs des 1 350 portions et de leurs quatre catégories. "
                                          "Les 16 références 2024 sont conservées ; Hockenheim utilise le meilleur Q2 officiel 2018 (1:12.152) "
                                          "et Nürburgring le meilleur Q2 officiel 2020 (1:25.390). Les vitesses par catégorie restent provisoires ; "
                                          "réglages et pilote non encore raccordés.")
                report["calibration_evidence"] = build_calibration_evidence_audit_v134()
                report["cota_alignment_pilot"] = build_cota_portion_alignment_pilot_v135()
                report["multi_circuit_alignment_audit"] = build_multi_circuit_portion_alignment_audit_v136()
                report["production_generation"]["ready"] = False
                report["production_generation"]["generated"] = False
                report["production_generation"]["simulation_started"] = False
                report["production_generation"]["reason"] = "base_chrono_detailed_but_remaining_race_components_are_still_in_development"
                return self._json(200, report)
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError, zipfile.BadZipFile) as error:
                return self._json(503, {"error": "source_evidence_audit_unavailable", "message": str(error)})
        if path == "/api/new-game/readiness":
            try:
                from V118.f1_new_game_readiness_v118 import build_new_game_readiness_v118
                readiness = build_new_game_readiness_v118()
                development = {
                    "circuit_geometry": ("available", "Geometrie_portions_F1_v2_audit_et_segments.xlsx / V67-V68",
                                         "18 circuits et 1 350 portions détaillées disponibles ; réserves qualité signalées pour Abu Dhabi, Zandvoort et Imola."),
                    "base_pace": ("available", "Ancres V130 / chronos V132 / raccord V275",
                                  "Les 18 chronos neutres de circuit sont calculés et raccordés aux plans V117. Les gains voiture V120 restent appliqués séparément."),
                    "driver_pace": ("in_development", "Profils pilote V51/V116 — calibration pilote-vers-secondes absente",
                                    "Les caractéristiques des pilotes sont disponibles, mais leur conversion en secondes par tour n'est pas calibrée. Aucun coefficient pilote n'est inventé."),
                    "race_distance": ("in_development", "Règle de format validée",
                                      "Format autour de 70 tours défini ; intégration automatique au calendrier en développement."),
                    "fuel": ("in_development", "Règle carburant validée",
                             "Charge automatique avec marge d'un ou deux tours ; consommation dynamique en développement."),
                    "settings": ("in_development", "Huit paramètres officiels validés",
                                 "Optima par GP et saison et plages ingénieur après essais en cours d'intégration."),
                    "tyre_strategy": ("in_development", "Règles pneus validées / V94",
                                      "Allocation, composés et règles d'utilisation validés ; usure et stratégie dynamique en développement."),
                    "weather_safety_car": ("in_development_randomized", "Moteur météo et événements",
                                           "Météo évolutive générée dynamiquement et aléatoirement ; aucun historique n'est rejoué."),
                    "incident_policy": ("in_development_randomized", "Contrat V127 / pont V128",
                                        "Incidents et décisions Safety Car générés dynamiquement et aléatoirement pendant la course ; aucun tour préprogrammé."),
                }
                for item in readiness["checks"]:
                    if item["key"] in development:
                        item["status"], item["source"], item["detail"] = development[item["key"]]
                readiness["missing_categories"] = [item["key"] for item in readiness["checks"] if item["status"] == "missing"]
                readiness["partial_categories"] = [item["key"] for item in readiness["checks"] if item["status"] == "partial"]
                readiness["development_categories"] = [item["key"] for item in readiness["checks"] if item["status"].startswith("in_development")]
                readiness["ready_for_simulation"] = False
                readiness["message"] = ("Les 18 chronos neutres de circuit sont calculés et la correction moteur/châssis est raccordée. "
                                        "La conversion pilote-vers-secondes, la politique d'incidents/Safety Car et plusieurs couches restent à terminer. "
                                        "La simulation reste verrouillée jusqu'à l'intégration et la validation de la chaîne complète.")
                return self._json(200, readiness)
            except (OSError, ValueError, zipfile.BadZipFile) as error:
                return self._json(503, {"error": "new_game_readiness_unavailable", "message": str(error)})
        if path == "/api/new-game/circuits":
            try:
                circuits = load_simplified_circuit_geometry_v115()
            except (OSError, ValueError, json.JSONDecodeError) as error:
                return self._json(503, {"error": "circuit_geometry_unavailable", "message": str(error)})
            return self._json(200, {
                "profile_scope": "geometry_only_not_race_calibration",
                "circuit_count": len(circuits), "circuits": list(circuits),
            })
        if path == "/api/new-game/setup-optima-status":
            try:
                from V245.setup_optima_readiness_v245 import build_setup_optima_readiness_report_v245
                return self._json(200, build_setup_optima_readiness_report_v245())
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
                return self._json(503, {"error": "setup_optima_status_unavailable", "message": str(error)})
        if path == "/api/new-game/setup-baselines":
            try:
                from V229.f1_realistic_circuit_setup_speed_envelopes_v229 import (
                    build_all_realistic_circuit_profiles_v229,
                )
                profiles = build_all_realistic_circuit_profiles_v229()
                gp = parse_qs(urlparse(self.path).query).get("gp", [None])[0]
                if gp:
                    selected = [item for item in profiles if item["gp"] == gp]
                    if not selected:
                        return self._json(404, {"error": "unknown_grand_prix", "gp": gp})
                    profiles = tuple(selected)
                return self._json(200, {
                    "source": "V229 circuit geometry and provisional game-design baselines",
                    "circuit_count": len(profiles),
                    "profiles": list(profiles),
                    "usage_policy": "provisional_recommendations_only_not_applied_to_race_engine",
                })
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
                return self._json(503, {"error": "setup_baselines_unavailable", "message": str(error)})
        if path == "/api/new-game/roster":
            try:
                roster = load_official_roster_v114()
            except (OSError, ValueError, zipfile.BadZipFile) as error:
                return self._json(503, {"error": "roster_unavailable", "message": str(error)})
            return self._json(200, {
                "drivers": list(roster), "driver_count": len(roster),
                "teams": list(OFFICIAL_TEAMS), "team_count": len(OFFICIAL_TEAMS),
            })
        if path == "/api/health":
            return self._json(200, {"status": "ok", "service": "f1-manager-v111"})
        if path == "/api/season":
            if not SEASON_FILE.is_file():
                return self._json(404, {"error": "no_season", "message": "Aucun championnat publié."})
            try:
                payload = validate_dashboard(json.loads(SEASON_FILE.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError, ValueError) as error:
                return self._json(503, {"error": "invalid_season", "message": str(error)})
            return self._json(200, payload)
        if path.startswith("/api/"):
            return self._json(404, {"error": "not_found"})
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def log_message(self, fmt, *args):
        # Keep hosting logs concise and avoid logging query-string contents.
        super().log_message("%s %s", self.command, urlparse(self.path).path)


def main():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), F1Handler)
    print(f"F1 Manager V111 listening on 0.0.0.0:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
