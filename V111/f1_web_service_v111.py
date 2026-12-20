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
        if path not in ("/api/new-game/validate", "/api/new-game/validate-engine-inputs", "/api/new-game/run-season"):
            return self._json(404, {"error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 65536:
                return self._json(413, {"error": "invalid_request_size"})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if path == "/api/new-game/validate":
                result = validate_new_game_draft_v114(payload)
            elif path == "/api/new-game/validate-engine-inputs":
                from V117.f1_season_plan_builder_v117 import build_season_plans_v117
                plans = build_season_plans_v117(payload)
                result = {
                    "status": "validated_not_started",
                    "ready_for_simulation": True,
                    "strategy_scope": "dry_slicks_only",
                    "simulation_started": False,
                    "driver_count": len(plans[0].cars),
                    "grand_prix_count": len(plans),
                    "grand_prix_order": [plan.gp for plan in plans],
                    "message": "All 18 race plans passed validation. No simulation was started.",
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
                launched = launch_season_v119(payload, SEASON_FILE)
                result = {key: launched[key] for key in (
                    "status", "simulation_started", "completed_grands_prix",
                    "driver_count", "grand_prix_order", "message"
                )}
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
        if path == "/api/new-game/readiness":
            try:
                from V118.f1_new_game_readiness_v118 import build_new_game_readiness_v118
                return self._json(200, build_new_game_readiness_v118())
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
