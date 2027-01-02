import copy
import json
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from fixtures_v117 import synthetic_complete_input

import f1_web_service_v111 as service


def dashboard():
    rows = [{"position": i, "driver": f"Driver {i}", "team": f"Team {(i-1)//3+1}", "elapsed_s": 100.0 + i} for i in range(1, 19)]
    return {
        "schema_version": 1,
        "completed_grands_prix": 1,
        "grand_prix_order": ["Abu Dhabi"],
        "rounds": [{"grand_prix": "Abu Dhabi", "classification": rows, "safety_car_laps": [], "safety_car_transitions": []}],
        "driver_championship": [{"driver": f"Driver {i}", "team": f"Team {(i-1)//3+1}"} for i in range(1, 19)],
        "team_championship": [{"team": f"Team {i}"} for i in range(1, 7)],
        "points_totals": {"drivers": 26, "teams": 26},
    }


class V111WebServiceTests(unittest.TestCase):
    def test_versioned_module_directories_are_available_to_runtime_imports(self):
        for version in ("V87", "V91", "V92", "V93", "V98", "V99", "V101", "V102", "V103", "V215", "V293"):
            path = str(Path(service.ROOT) / version)
            self.assertTrue(Path(path).is_dir(), path)
            self.assertIn(path, service.sys.path)
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.file = Path(self.temp.name) / "season.json"
        self.patch = patch.object(service, "SEASON_FILE", self.file)
        self.patch.start()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.patch.stop()
        self.temp.cleanup()

    def test_health_endpoint(self):
        with urlopen(self.base + "/api/health") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response)["status"], "ok")

    def test_missing_season_is_not_replaced_by_fake_data(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/season")
        self.assertEqual(caught.exception.code, 404)
        self.assertEqual(json.loads(caught.exception.read())["error"], "no_season")

    def test_published_valid_dashboard_is_served(self):
        expected = dashboard()
        self.file.write_text(json.dumps(expected), encoding="utf-8")
        with urlopen(self.base + "/api/season") as response:
            self.assertEqual(json.load(response), expected)

    def test_invalid_dashboard_is_not_served(self):
        self.file.write_text(json.dumps({"schema_version": 1, "rounds": []}), encoding="utf-8")
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/season")
        self.assertEqual(caught.exception.code, 503)

    def test_non_finite_points_are_rejected(self):
        invalid = dashboard()
        invalid["points_totals"] = {"drivers": float("inf"), "teams": float("inf")}
        with self.assertRaisesRegex(ValueError, "Non-finite points totals"):
            service.validate_dashboard(invalid)

    def test_malformed_classification_rows_are_rejected(self):
        invalid = dashboard()
        invalid["rounds"][0]["classification"] = ["not a row"] * 18
        with self.assertRaisesRegex(ValueError, "malformed classification row"):
            service.validate_dashboard(invalid)

    def test_non_finite_elapsed_times_are_rejected(self):
        invalid = dashboard()
        invalid["rounds"][0]["classification"][0]["elapsed_s"] = float("nan")
        with self.assertRaisesRegex(ValueError, "non-finite elapsed time"):
            service.validate_dashboard(invalid)

    def test_live_race_route_serves_dedicated_screen(self):
        with urlopen(self.base + "/race") as response:
            html = response.read().decode("utf-8")
            self.assertEqual(response.status, 200)
            self.assertIn("Grand Prix en direct", html)
            self.assertIn("/api/race/session", html)
            self.assertIn("Ingénieur de course", html)
            self.assertIn("Appliquer le moteur", html)
            self.assertIn('id="resumeRace"', html)
            self.assertIn("Valider et continuer", html)
            self.assertIn('command({continue:true})', html)
            # No legacy STOP/RELEASE label is part of the current race-screen contract.
            self.assertIn('id="raceControlPanel"', html)
            self.assertIn('id="raceControlFlag"', html)
            self.assertIn('id="incidentHistory"', html)
            self.assertIn('id="penaltyRows"', html)
            self.assertIn('id="penaltyHistory"', html)
            self.assertIn('id="stewardHistory"', html)
            self.assertIn('id="raceControlHistory"', html)
            self.assertIn('role="alert"', html)

    def test_unknown_live_race_session_returns_404(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/race/session/missing-session")
        self.assertEqual(caught.exception.code, 404)
        self.assertEqual(json.loads(caught.exception.read())["error"], "unknown_race_session")

    def test_new_game_route_serves_configuration_screen(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
            self.assertEqual(response.status, 200)
            self.assertIn("F1 Manager — Nouvelle partie", html)
            self.assertIn("Enregistrer ma configuration", html)
            self.assertIn("Benetton", html)
            self.assertIn("api/new-game/roster", html)
            self.assertIn('id="v117ManifestPanel"', html)
            self.assertIn('id="v117ManifestSummary"', html)
            self.assertIn('id="v117ManifestDetails"', html)
            self.assertIn('fetch("./api/new-game/input-manifest"', html)
            self.assertIn("api/new-game/setup-optima-status", html)
            self.assertIn('id="fpSetupStatus"', html)
            self.assertIn('id="setupOptimaStatus"', html)
            self.assertIn("api/new-game/circuits", html)
            self.assertIn("api/new-game/car-potential", html)
            self.assertIn("api/new-game/base-chrono-detailed", html)
            self.assertIn("api/new-game/calibration-evidence", html)
            self.assertIn("api/new-game/portion-alignment-pilot", html)
            self.assertIn("api/new-game/portion-alignment-multi-audit", html)
            self.assertIn("Validation multi-circuit des portions — V136", html)
            self.assertIn("Alignement GPS vers portions — Austin/COTA V135", html)
            self.assertIn("Audit de calibration télémétrique — V134", html)
            self.assertIn("Chronos détaillés par portions — V132", html)
            self.assertIn("Chronos détaillés par portions — V132", html)
            self.assertIn("api/new-game/race-reference", html)
            self.assertIn("Références historiques de course", html)
            self.assertIn("Références historiques complémentaires", html)
            self.assertIn("api/new-game/legacy-reference", html)
            self.assertIn("Potentiel statique de la voiture par GP", html)
            self.assertEqual(html.count("Potentiel statique de la voiture par GP"), 1)
            self.assertEqual(html.count('fetch("./api/new-game/car-potential?team="'), 1)
            self.assertNotIn("carPotentialStatus", html)
            self.assertNotIn("carPotentialRows", html)
            self.assertIn('id="playerSetupPanel"', html)
            self.assertIn('id="playerSetupGp"', html)
            self.assertIn('id="playerSetupDriver"', html)
            self.assertIn('id="playerSetupProgress"', html)
            self.assertIn('playerSetup_', html)
            self.assertIn('player_setups_by_gp:storedDraft.player_setups_by_gp||{}', html)
            self.assertIn("player_team:team", html)
            self.assertIn('teamSelect.addEventListener("change",()=>{renderDrivers();save();});', html)
            self.assertIn('player_setup_draft:storedDraft.player_setup_draft||{}', html)
            for parameter in ("front_wing", "rear_wing", "ride_height", "engine_race_mode", "engine_qualifying_mode", "suspension", "brake_balance", "differential"):
                self.assertIn('"'+parameter+'"', html)
            for gp in ("Silverstone", "Monza", "Imola", "Hockenheim", "Nürburgring", "Zandvoort", "Bahreïn", "Chine"):
                self.assertIn('"'+gp+'"', html)
            self.assertIn("tyre_management", html)

    def test_rain_season_route_rejects_non_object_payload_before_readiness_check(self):
        request = Request(
            self.base + "/api/new-game/run-rain-season",
            data=json.dumps([]).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)
        self.assertIn("JSON object payload", json.loads(caught.exception.read())["message"])
        self.assertFalse(self.file.exists())

    def test_rain_season_route_remains_blocked_until_v302_readiness_is_complete(self):
        from unittest.mock import patch
        payload = synthetic_complete_input()
        payload.update({"rain_intensity": 0.6, "rain_override": True})
        request = Request(
            self.base + "/api/new-game/run-rain-season",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with patch(
            "V302.readiness_overlay_v302.build_new_game_readiness_v302",
            return_value={
                "ready_for_simulation": False,
                "missing_categories": [],
                "partial_categories": ["base_pace", "incident_policy"],
                "message": "Readiness gate intentionally closed in test",
            },
        ):
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
        self.assertEqual(caught.exception.code, 423)
        result = json.loads(caught.exception.read())
        self.assertEqual(result["error"], "season_not_ready")
        self.assertFalse(self.file.exists())

    def test_rain_season_route_calls_v321_only_after_readiness_gate(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        payload = synthetic_complete_input()
        payload.update({"rain_intensity": 0.42, "rain_override": None})
        expected = SimpleNamespace(
            published=SimpleNamespace(
                season=SimpleNamespace(
                    completed_grands_prix=18,
                    championship=SimpleNamespace(drivers=[{}] * 18),
                    grand_prix_order=tuple(payload["rounds"][i]["gp"] for i in range(18)),
                ),
                dashboard_path=self.file,
                dashboard={"weather_integration": {"version": "V296"}},
            ),
            preparation={"opponent_ai": None, "tyre_strategy": None},
            rain_intensity=0.42,
            rain_override=None,
        )
        request = Request(
            self.base + "/api/new-game/run-rain-season",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with patch(
            "V302.readiness_overlay_v302.build_new_game_readiness_v302",
            return_value={"ready_for_simulation": True, "missing_categories": [], "partial_categories": []},
        ), patch(
            "V321.rain_season_launch_v321.launch_rain_season_v321",
            return_value=expected,
        ) as launch:
            with urlopen(request) as response:
                result = json.load(response)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["weather_integration"]["version"], "V296")
        self.assertEqual(launch.call_args.kwargs["rain_intensity"], 0.42)
        self.assertIsNone(launch.call_args.kwargs["rain_override"])
        self.assertIsNone(launch.call_args.kwargs["plan_adjuster"])

    def test_free_practice_plan_includes_setup_race_integration_status(self):
        payload = {
            "schema_version": 1,
            "programs": ["aerodynamics", "mechanical_grip", "braking"],
            "teammate_parameters": [],
        }
        request = Request(
            self.base + "/api/new-game/free-practice/plan",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["version"], "V236")
        self.assertEqual(result["session_count"], 3)
        self.assertIn("setup_integration", result)
        self.assertTrue(result["setup_integration"]["free_practice_feedback_available"])
        self.assertFalse(result["setup_integration"]["setup_penalty_applied_to_race"])
        self.assertFalse(result["setup_integration"]["hidden_optima_exposed"])

    def test_setup_optima_status_reports_approved_engine_calibration_without_exposing_targets(self):
        with urlopen(self.base + "/api/new-game/setup-optima-status") as response:
            data = json.load(response)
        self.assertEqual(data["version"], "V245")
        self.assertEqual(data["official_gp_count"], 18)
        self.assertEqual(data["shared_targets_loaded"], 324)
        self.assertEqual(data["engine_targets_required"], 216)
        self.assertEqual(data["engine_targets_approved"], 216)
        self.assertEqual(data["engine_calibration_status"], "APPROVED")
        self.assertTrue(data["ready_for_penalty_calculation"])
        self.assertFalse(data["hidden_optima_exposed"])
        self.assertIn("prêt", data["message"])

    def test_source_evidence_audit_endpoint_keeps_historical_data_out_of_game_inputs(self):
        try:
            with urlopen(self.base + "/api/new-game/source-audit") as response:
                data = json.load(response)
        except HTTPError as error:
            self.fail("source audit endpoint returned " + str(error.code) + ": " + error.read().decode("utf-8"))
        self.assertEqual(data["audit_version"], "V129")
        self.assertEqual(data["historical_reference"]["matched_gp_count"], 16)
        self.assertEqual(data["historical_reference"]["game_gp_count"], 18)
        self.assertFalse(data["production_generation"]["ready"])
        self.assertFalse(data["production_generation"]["generated"])
        categories = {row["key"]: row for row in data["categories"]}
        self.assertEqual(categories["circuit_geometry"]["status"], "available")
        self.assertEqual(data["portion_geometry"]["circuit_count"], 18)
        self.assertEqual(data["portion_geometry"]["portion_count"], 1350)
        self.assertEqual(categories["car_potential"]["status"], "available")
        self.assertEqual(categories["base_pace"]["status"], "in_development")
        self.assertEqual(data["base_chrono"]["anchored_circuit_count"], 18)
        self.assertEqual(categories["race_distance"]["status"], "in_development")
        self.assertEqual(categories["fuel"]["status"], "in_development")
        self.assertEqual(categories["settings"]["status"], "in_development")
        self.assertEqual(categories["weather"]["status"], "in_development_randomized")
        self.assertEqual(categories["incident_policy"]["status"], "in_development_randomized")
        self.assertEqual(categories["historical_pace_reference"]["status"], "reference_only")
        self.assertEqual(data["production_generation"]["blocked_categories"], [])
        self.assertIn("incident_policy", data["production_generation"]["development_categories"])
    def test_readiness_endpoint_serves_v302_evidence_without_opening_simulation(self):
        with urlopen(self.base + "/api/new-game/readiness") as response:
            data = json.load(response)
        checks = {row["key"]: row for row in data["checks"]}
        self.assertEqual(data["readiness_overlay_version"], "V302")
        self.assertEqual(checks["circuit_geometry"]["status"], "available")
        self.assertEqual(checks["base_pace"]["status"], "available")
        self.assertEqual(checks["driver_pace"]["status"], "in_development")
        self.assertEqual(checks["race_distance"]["status"], "available")
        self.assertEqual(checks["fuel"]["status"], "available")
        self.assertEqual(checks["settings"]["status"], "available")
        self.assertEqual(checks["tyre_strategy"]["status"], "in_development")
        self.assertEqual(checks["weather_safety_car"]["status"], "in_development")
        self.assertEqual(checks["incident_policy"]["status"], "missing")
        self.assertFalse(data["ready_for_simulation"])
        self.assertFalse(data["simulation_started"])
        self.assertNotIn("base_pace", data["development_categories"])
        self.assertIn("driver_pace", data["development_categories"])
        self.assertEqual(data["missing_categories"], ["incident_policy"])
        self.assertEqual(data["partial_categories"], [])
        self.assertIn("no approved production", checks["incident_policy"]["detail"])
        self.assertNotIn("randomized", checks["incident_policy"]["status"])

    def test_historical_race_reference_endpoint_returns_16_real_gp_profiles(self):
        with urlopen(self.base + "/api/new-game/race-reference") as response:
            data = json.load(response)
        self.assertEqual(data["source_year"], 2024)
        self.assertEqual(data["game_gp_count"], 18)
        self.assertEqual(data["matched_gp_count"], 16)
        self.assertEqual(data["unmatched_gps"], ["Hockenheim", "Nürburgring"])
        self.assertTrue(all(item["status"] == "historical_reference_available"
                            for item in data["references"] if item["gp"] not in data["unmatched_gps"]))
        with urlopen(self.base + "/api/new-game/race-reference?gp=Abu%20Dhabi") as response:
            selected = json.load(response)
        self.assertEqual(selected["reference"]["gp"], "Abu Dhabi")
        self.assertEqual(selected["reference"]["status"], "historical_reference_available")

    def test_legacy_reference_endpoint_returns_two_german_qualifying_profiles_and_monaco_views(self):
        with urlopen(self.base + "/api/new-game/legacy-reference") as response:
            data = json.load(response)
        self.assertEqual(data["historical_record_count"], 40)
        self.assertEqual(data["timed_lap_count"], 39)
        self.assertEqual(data["missing_lap_time_count"], 1)
        self.assertEqual(data["usage_policy"], "read_only_reference_only_no_calendar_or_physics_changes")
        refs = {row["gp"]: row for row in data["references"]}
        self.assertEqual(set(refs), {"Hockenheim", "Nürburgring"})
        self.assertEqual(refs["Hockenheim"]["season"], 2019)
        self.assertEqual(refs["Hockenheim"]["qualifying_record_count"], 20)
        self.assertEqual(refs["Hockenheim"]["timed_record_count"], 19)
        self.assertEqual(refs["Hockenheim"]["pole_driver"], "HAM")
        self.assertAlmostEqual(refs["Hockenheim"]["pole_lap_s"], 71.767)
        self.assertEqual(refs["Nürburgring"]["season"], 2020)
        self.assertEqual(refs["Nürburgring"]["qualifying_record_count"], 20)
        self.assertEqual(refs["Nürburgring"]["pole_driver"], "BOT")
        self.assertAlmostEqual(refs["Nürburgring"]["pole_lap_s"], 85.269)
        self.assertIn("no sectors", data["data_limit"].lower())
        self.assertEqual(data["monaco"]["status"], "outside_18_gp_calendar")
        self.assertEqual(data["monaco"]["view_count"], 2)
        self.assertFalse(data["monaco"]["independent_sources"])
        self.assertEqual(data["monaco"]["reference_a"]["qualifying_record_count"], 20)
        self.assertEqual(data["monaco"]["reference_b"]["team_qualifying_count"], 10)

    def test_legacy_reference_endpoint_filters_known_gp_and_rejects_unknown(self):
        with urlopen(self.base + "/api/new-game/legacy-reference?gp=Hockenheim") as response:
            selected = json.load(response)
        self.assertEqual(len(selected["references"]), 1)
        self.assertEqual(selected["references"][0]["gp"], "Hockenheim")
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/new-game/legacy-reference?gp=Monaco")
        self.assertEqual(caught.exception.code, 404)
        self.assertEqual(json.loads(caught.exception.read())["error"], "unknown_grand_prix")

    def test_multi_circuit_alignment_audit_endpoint_keeps_abu_dhabi_rejected(self):
        with urlopen(self.base + "/api/new-game/portion-alignment-multi-audit") as response:
            data = json.load(response)
        self.assertEqual(data["audit_version"], "V136")
        rows = {row["gp"]: row for row in data["circuits"]}
        self.assertEqual(rows["États-Unis"]["status"], "accepted_for_pilot")
        self.assertEqual(rows["Monza"]["status"], "accepted_for_pilot")
        self.assertEqual(rows["Abu Dhabi"]["status"], "rejected_geometry_mismatch")
        self.assertFalse(data["conclusion"]["production_calibration_ready"])
        self.assertFalse(data["conclusion"]["production_coefficients_changed"])

    def test_cota_portion_alignment_pilot_endpoint_is_experimental_and_read_only(self):
        with urlopen(self.base + "/api/new-game/portion-alignment-pilot") as response:
            data = json.load(response)
        self.assertEqual(data["pilot_version"], "V135")
        self.assertEqual(data["alignment"]["lap_start_track_point_index"], 6)
        self.assertEqual(data["alignment"]["v132_portion_sequence_start_point_index"], 1080)
        self.assertLess(data["alignment"]["alignment_rmse_m"], 7.0)
        self.assertEqual(data["status"]["calibration_status"], "single_circuit_pilot_only_not_production")
        self.assertFalse(data["status"]["production_coefficients_changed"])
        self.assertFalse(data["status"]["simulation_started"])

    def test_calibration_evidence_endpoint_exposes_coverage_and_rejected_fit(self):
        with urlopen(self.base + "/api/new-game/calibration-evidence") as response:
            data = json.load(response)
        self.assertEqual(data["audit_version"], "V134")
        self.assertEqual(data["coverage"]["telemetry_circuit_count"], 16)
        self.assertEqual(data["coverage"]["raw_car_data_circuit_count"], 13)
        self.assertEqual(data["coverage"]["aggregated_only_circuit_count"], 3)
        self.assertFalse(data["production_policy"]["calibration_ready"])
        self.assertFalse(data["production_policy"]["simulation_started"])
        self.assertEqual(data["four_category_global_fit_diagnostic"]["status"],
                         "rejected_diagnostic_only_not_production")

    def test_detailed_portion_chrono_endpoint_returns_all_18_circuits_and_1350_portions(self):
        with urlopen(self.base + "/api/new-game/base-chrono-detailed?team=Ferrari") as response:
            data = json.load(response)
        self.assertEqual(data["api_version"], "V133")
        self.assertEqual(data["portion_count"], 1350)
        self.assertEqual(data["covered_circuit_count"], 18)
        self.assertEqual(len(data["results"]), 18)
        self.assertEqual(data["results"][0]["team"], "Ferrari")
        self.assertEqual(data["results"][0]["portion_count"], 112)
        self.assertAlmostEqual(data["results"][0]["base_chrono_s"],
                               data["results"][0]["best_qualifying_lap_2024_s"] - 1.0, places=10)
        self.assertFalse(data["simulation_started"])

    def test_car_potential_endpoint_returns_selected_team_18_gp_matrix(self):
        with urlopen(self.base + "/api/new-game/car-potential?team=Ferrari") as response:
            data = json.load(response)
        self.assertEqual(data["scope"], "static_engine_and_chassis_only")
        self.assertEqual(data["team"], "Ferrari")
        self.assertEqual(data["cell_count"], 18)
        self.assertEqual(data["results"][0]["gp"], "Abu Dhabi")
        self.assertAlmostEqual(data["results"][0]["car_gain_s_per_lap"], -0.01242325911705223, places=12)

    def test_car_potential_endpoint_returns_all_108_cells_without_team_filter(self):
        with urlopen(self.base + "/api/new-game/car-potential") as response:
            data = json.load(response)
        self.assertEqual(data["cell_count"], 108)
        self.assertEqual(len(data["results"]), 108)

    def test_car_potential_endpoint_rejects_unknown_team(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/new-game/car-potential?team=Lotus")
        self.assertEqual(caught.exception.code, 400)

    def test_official_roster_endpoint_reads_committed_historical_archive(self):
        with urlopen(self.base + "/api/new-game/roster") as response:
            data = json.load(response)
        self.assertEqual(data["driver_count"], 18)
        self.assertEqual(data["team_count"], 6)
        self.assertEqual(len(data["drivers"]), 18)
        self.assertEqual(len(set(row["team"] for row in data["drivers"])), 6)
        attributes = ("setup", "overtaking", "defense", "qualifying", "risk", "tyre_management", "fast_corner", "slow_corner", "tactics", "pressure", "dry", "wet")
        for driver in data["drivers"]:
            self.assertTrue(all(60 <= driver[key] <= 100 for key in attributes))

    def test_simplified_circuit_geometry_endpoint_returns_18_profiles(self):
        with urlopen(self.base + "/api/new-game/circuits") as response:
            data = json.load(response)
        self.assertEqual(data["circuit_count"], 18)
        self.assertEqual(data["profile_scope"], "geometry_only_not_race_calibration")
        self.assertEqual(data["circuits"][0]["gp"], "Abu Dhabi")
        self.assertTrue(all(x["profile_status"] == "simplified_geometry_only" for x in data["circuits"]))

    def test_new_game_validation_endpoint_rejects_incomplete_calendar(self):
        payload = {"schema_version": 1, "seasonName": "Saison test", "team": "Ferrari", "rounds": list(range(17))}
        request = Request(self.base + "/api/new-game/validate", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)
        self.assertEqual(json.loads(caught.exception.read())["error"], "invalid_new_game_draft")

    def test_new_game_validation_endpoint_returns_official_roster(self):
        payload = {"schema_version": 1, "seasonName": "Saison test", "team": "Ferrari", "rounds": list(range(18))}
        request = Request(self.base + "/api/new-game/validate", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["roster_count"], 18)
        self.assertEqual(result["team_count"], 6)
        self.assertFalse(result["ready_for_simulation"])
        self.assertTrue(result["missing_engine_inputs"])
        self.assertIn("setup_integration", result)
        self.assertFalse(result["setup_integration"]["setup_penalty_applied_to_race"])

    def test_engine_input_validation_endpoint_builds_18_plans_without_running(self):
        payload = synthetic_complete_input()
        for driver_input in payload["drivers"]:
            driver_input.pop("initial_fuel_kg")
        request = Request(self.base + "/api/new-game/validate-engine-inputs", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["status"], "validated_not_started")
        self.assertFalse(result["ready_for_simulation"])
        self.assertTrue(result["engine_plans_ready"])
        self.assertEqual(result["strategy_scope"], "dry_slicks_only")
        self.assertFalse(result["simulation_started"])
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(result["grand_prix_count"], 18)
        self.assertEqual(result["fuel_calculated_driver_count"], 18)
        self.assertFalse(result["simulation_started"])
        self.assertIn("setup_integration", result)
        self.assertFalse(result["setup_integration"]["setup_penalty_applied_to_race"])

    def test_dynamic_season_preflight_accepts_18_rounds_without_fixed_safety_car(self):
        payload = copy.deepcopy(synthetic_complete_input())
        for item in payload["rounds"]:
            item["safety_car"] = None
        request = Request(
            self.base + "/api/new-game/validate-dynamic-season-inputs",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["status"], "validated_dynamic_policy_binding_required")
        self.assertTrue(result["ready_for_policy_binding"])
        self.assertFalse(result["ready_for_simulation"])
        self.assertFalse(result["simulation_started"])
        self.assertTrue(result["dynamic_safety_car_required"])
        self.assertFalse(result["fixed_safety_car_schedules_allowed"])
        self.assertTrue(result["incident_source_required"])
        self.assertTrue(result["safety_car_policy_required"])
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(result["grand_prix_count"], 18)

    def test_dynamic_season_preflight_rejects_preprogrammed_safety_car(self):
        payload = synthetic_complete_input()
        request = Request(
            self.base + "/api/new-game/validate-dynamic-season-inputs",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)
        self.assertIn(
            "pre-programmed Safety Car schedules are forbidden",
            json.loads(caught.exception.read())["message"],
        )

    def test_run_season_endpoint_is_locked_until_readiness_is_approved(self):
        payload = synthetic_complete_input()
        request = Request(self.base + "/api/new-game/run-season", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 423)
        self.assertEqual(json.loads(caught.exception.read())["error"], "season_not_ready")
        self.assertFalse(self.file.exists())

    def test_run_season_rejects_non_object_payload_before_readiness_check(self):
        for payload in (None, [], "season"):
            with self.subTest(payload=payload):
                request = Request(self.base + "/api/new-game/run-season", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
                with patch("V302.readiness_overlay_v302.build_new_game_readiness_v302") as readiness:
                    with self.assertRaises(HTTPError) as caught:
                        urlopen(request)
                self.assertEqual(caught.exception.code, 400)
                self.assertEqual(json.loads(caught.exception.read())["error"], "invalid_new_game_input")
                readiness.assert_not_called()
                self.assertFalse(self.file.exists())

    def test_run_season_endpoint_executes_only_after_readiness_gate_opens(self):
        payload = synthetic_complete_input()
        for row in payload["rounds"]:
            row.pop("air_temp_c", None)
            row.pop("track_temp_c", None)
        ready = {"ready_for_simulation": True, "missing_categories": [], "partial_categories": [], "message": "ready"}
        with patch("V302.readiness_overlay_v302.build_new_game_readiness_v302", return_value=ready):
            request = Request(self.base + "/api/new-game/run-season", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request) as response:
                result = json.load(response)
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(len(result["grand_prix_order"]), 18)
        self.assertEqual(result["procedural_weather"]["version"], "V293")
        self.assertEqual(result["procedural_weather"]["generator_version"], "V292")
        self.assertEqual(result["procedural_weather"]["grand_prix_count"], 18)
        self.assertEqual(result["procedural_weather"]["generated_grand_prix_count"], 18)
        self.assertFalse(result["procedural_weather"]["wet_race_physics_integrated"])
        saved = json.loads(self.file.read_text(encoding="utf-8"))
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(saved["procedural_weather"]["generated_grand_prix_count"], 18)

    def test_run_season_endpoint_preserves_existing_season_after_readiness_gate(self):
        self.file.write_text('{"previous_season":true}', encoding="utf-8")
        payload = synthetic_complete_input()
        ready = {"ready_for_simulation": True, "missing_categories": [], "partial_categories": [], "message": "ready"}
        with patch("V302.readiness_overlay_v302.build_new_game_readiness_v302", return_value=ready):
            request = Request(self.base + "/api/new-game/run-season", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
        self.assertEqual(caught.exception.code, 409)
        self.assertEqual(json.loads(self.file.read_text(encoding="utf-8")), {"previous_season": True})

    def test_engine_input_validation_endpoint_rejects_incomplete_payload(self):
        request = Request(self.base + "/api/new-game/validate-engine-inputs", data=json.dumps({"schema_version": 1, "drivers": [], "rounds": []}).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)
        self.assertEqual(json.loads(caught.exception.read())["error"], "invalid_new_game_input")

    def test_car_potential_endpoint_returns_selected_team_18_gp(self):
        with urlopen(self.base + "/api/new-game/car-potential?team=Ferrari") as response:
            result = json.load(response)
        self.assertEqual(result["scope"], "static_engine_and_chassis_only")
        self.assertEqual(result["team"], "Ferrari")
        self.assertEqual(result["cell_count"], 18)
        self.assertEqual(len(result["results"]), 18)
        self.assertEqual(result["results"][0]["gp"], "Abu Dhabi")
        self.assertEqual(result["results"][-1]["gp"], "Chine")

    def test_car_potential_endpoint_returns_complete_108_cell_matrix(self):
        with urlopen(self.base + "/api/new-game/car-potential") as response:
            result = json.load(response)
        self.assertIsNone(result["team"])
        self.assertEqual(result["cell_count"], 108)
        self.assertEqual(len(result["results"]), 108)

    def test_new_game_page_displays_v120_car_potential(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        self.assertIn("Potentiel statique de la voiture par GP", html)
        self.assertIn("/api/new-game/car-potential?team=", html)
        self.assertIn("data.results.map", html)
        self.assertEqual(html.count("Potentiel statique de la voiture par GP"), 1)
        self.assertNotIn("carPotentialRows", html)
        self.assertNotIn("carPotentialStatus", html)

    def test_root_serves_existing_mobile_interface(self):
        with urlopen(self.base + "/") as response:
            html = response.read().decode("utf-8")
        self.assertIn("F1 Manager", html)
        self.assertIn('name="viewport"', html)

    def test_v273_seed_endpoint_is_reproducible_and_preserves_explicit_values(self):
        payload = {"schema_version": 1, "season_name": "Saison 2027"}
        def post(body):
            request = Request(
                self.base + "/api/new-game/seeds",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request) as response:
                return json.load(response)
        first = post(payload)
        second = post(payload)
        self.assertEqual(first, second)
        self.assertEqual(first["generator_version"], "V273")
        self.assertEqual(first["grand_prix_count"], 18)
        self.assertEqual(len(first["seeds"]), 18)
        gp = first["seeds"][0]["gp"]
        preserved = post({**payload, "seeds": {gp: 987654321}})
        self.assertEqual(preserved["seeds"][0]["seed"], 987654321)
        self.assertEqual(preserved["seeds"][0]["source"], "explicit")

    def test_v273_seed_endpoint_rejects_invalid_payload(self):
        request = Request(
            self.base + "/api/new-game/seeds",
            data=json.dumps({"schema_version": 1, "season_name": ""}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)

    def test_v117_input_manifest_endpoint_reports_blockers_without_starting_simulation(self):
        with urlopen(self.base + "/api/new-game/input-manifest") as response:
            result = json.load(response)
        self.assertEqual(result["manifest_version"], "V264")
        self.assertEqual(result["contract"], "V117")
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(result["team_count"], 6)
        self.assertEqual(result["grand_prix_count"], 18)
        self.assertFalse(result["ready_for_simulation"])
        self.assertFalse(result["simulation_started"])
        self.assertEqual(result["unresolved_field_instances"], 0)
        self.assertEqual(result["status_counts"]["launcher_calculation"], 36)
        self.assertEqual(result["resolved_strategy_field_instances"], 36)
        self.assertEqual(result["status_counts"]["player_input_and_ai_policy"], 18)
        self.assertEqual(result["status_counts"]["launcher_strategy_binding"], 18)
        self.assertEqual(result["status_counts"]["engine_default"], 36)
        self.assertTrue(all(
            next(field for field in gp["fields"] if field["key"] == "race_laps")["status"] == "available"
            for gp in result["rounds"]
        ))
        self.assertTrue(all(next(field for field in gp["fields"] if field["key"] == "base_lap_time_s")["status"] == "available" for gp in result["rounds"]))
        self.assertEqual(result["status_counts"]["optional_no_deployment"], 18)
        self.assertEqual(result["status_counts"]["optional_no_deployment"], 18)
        self.assertEqual(result["generation_policy"], "explicit_sources_only_no_unapproved_defaults")


    def test_new_game_player_setup_editor_matches_official_v257_contract(self):
        import re
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V257.opponent_ai_season_binding_v257 import PARAMETER_ORDER

        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")

        gps_match = re.search(r"</script><script>\s*\(\(\)=>\{const gps=(\[.*?\]);const params=", html, re.S)
        self.assertIsNotNone(gps_match)
        editor_gps = json.loads(gps_match.group(1))
        self.assertEqual(editor_gps, list(OFFICIAL_GPS))

        params_match = re.search(r"</script><script>\s*\(\(\)=>\{const gps=\[.*?\];const params=(\[.*?\]);const key=", html, re.S)
        self.assertIsNotNone(params_match)
        editor_params = [item[0] for item in json.loads(params_match.group(1))]
        self.assertEqual(editor_params, list(PARAMETER_ORDER))

        self.assertGreaterEqual(html.count('const key="f1-manager-new-game-draft-v1"'), 2)
        self.assertIn("player_team:team", html)
        self.assertIn("saved.player_setups_by_gp=payload()", html)
        self.assertIn('const compounds=["Soft","Medium","Hard"]', html)
        self.assertIn("saved.player_setup_draft=draftInputs", html)
        self.assertIn("Number.isInteger(Number(raw))", html)
        self.assertIn("Number(raw)>=0&&Number(raw)<=100", html)


    def test_player_tyre_strategy_endpoint_validates_all_54_explicit_choices(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, load_official_roster_v114
        drivers = [row["driver"] for row in load_official_roster_v114() if row["team"] == "Ferrari"]
        choices = {
            gp: {
                driver: {"starting_compound": "Soft",
                         "pit_stops": [{"lap": 10, "compound": "Hard"}]}
                for driver in drivers
            }
            for gp in OFFICIAL_GPS
        }
        request = Request(
            self.base + "/api/new-game/validate-tyre-strategies",
            data=json.dumps({"schema_version": 1, "player_team": "Ferrari",
                             "player_tyre_strategies_by_gp": choices}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["version"], "V285")
        self.assertEqual(result["status"], "validated_not_started")
        self.assertFalse(result["simulation_started"])
        self.assertEqual(result["validated_driver_gp_strategies"], 54)
        self.assertEqual(result["explicit_pit_stops"], 54)
        self.assertFalse(result["ai_strategies_generated"])

    def test_player_tyre_strategy_endpoint_rejects_missing_driver_choice(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, load_official_roster_v114
        drivers = [row["driver"] for row in load_official_roster_v114() if row["team"] == "Ferrari"]
        choices = {
            gp: {
                driver: {"starting_compound": "Soft",
                         "pit_stops": [{"lap": 10, "compound": "Hard"}]}
                for driver in drivers
            }
            for gp in OFFICIAL_GPS
        }
        choices[OFFICIAL_GPS[0]].pop(drivers[0])
        request = Request(
            self.base + "/api/new-game/validate-tyre-strategies",
            data=json.dumps({"schema_version": 1, "player_team": "Ferrari",
                             "player_tyre_strategies_by_gp": choices}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)
        self.assertIn("exactly the three drivers", json.loads(caught.exception.read())["message"])

    def test_new_game_page_exposes_player_tyre_strategy_editor_and_validation(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        self.assertIn('id="playerTyreStrategyPanel"', html)
        self.assertIn('id="playerTyreGp"', html)
        self.assertIn('id="playerTyreDriver"', html)
        self.assertIn('id="validatePlayerTyres"', html)
        self.assertIn("./api/new-game/validate-tyre-strategies", html)
        self.assertIn("player_tyre_strategies_by_gp", html)
        self.assertIn("player_tyre_strategy_draft", html)
        self.assertIn("V272", html)
        self.assertIn('id="opponentAiDifficulty"', html)
        self.assertIn('value="adaptive"', html)
        self.assertIn('value="easy"', html)
        self.assertIn('value="normal"', html)
        self.assertIn('value="hard"', html)
        self.assertIn("aucune simulation", html.lower())


    def test_player_tyre_strategy_engine_input_endpoint_binds_v288_adaptive_policy_for_all_324_driver_gp_choices(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116

        payload = synthetic_complete_input()
        payload["player_team"] = "Ferrari"
        payload["opponent_ai_seed"] = 2027
        player_drivers = tuple(
            profile.driver for profile in load_driver_profiles_v116()
            if profile.team == "Ferrari"
        )
        self.assertEqual(len(player_drivers), 3)
        parameters = (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential",
        )
        payload["player_setups_by_gp"] = {
            gp: {driver: {parameter: 50 for parameter in parameters} for driver in player_drivers}
            for gp in OFFICIAL_GPS
        }
        payload["engineer_setup_ranges_by_gp_driver"] = {
            gp: {
                driver: {
                    "finalized": True, "gp": gp, "driver": driver,
                    "parameters": {
                        parameter: {"range_min": 40, "range_max": 60}
                        for parameter in parameters
                    },
                }
                for driver in player_drivers
            }
            for gp in OFFICIAL_GPS
        }
        payload["player_tyre_strategies_by_gp"] = {
            gp: {
                driver: {
                    "starting_compound": "Soft",
                    "pit_stops": [{"lap": 2, "compound": "Hard"}],
                }
                for driver in player_drivers
            }
            for gp in OFFICIAL_GPS
        }
        request = Request(
            self.base + "/api/new-game/validate-engine-inputs",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["status"], "validated_not_started")
        self.assertFalse(result["simulation_started"])
        self.assertFalse(result["ready_for_simulation"])
        self.assertTrue(result["engine_plans_ready"])
        self.assertTrue(result["strategy_binding_complete"])
        self.assertTrue(result["setup_integration"]["setup_penalty_applied_to_race"])
        self.assertEqual(result["opponent_ai"]["human_setup_fiche_count"], 54)
        self.assertEqual(result["grand_prix_count"], 18)
        self.assertEqual(result["tyre_strategy"]["version"], "V286")
        self.assertEqual(result["tyre_strategy"]["driver_decisions"], 324)
        self.assertEqual(result["tyre_strategy"]["opponent_team_policy_calls"], 90)
        self.assertEqual(result["tyre_strategy"]["opponent_driver_decisions"], 270)
        self.assertIn("V288 public-roster-adaptive", result["tyre_policy"])
        self.assertEqual(result["opponent_ai_difficulty"]["version"], "V288")
        self.assertEqual(result["opponent_ai_difficulty"]["requested"], "adaptive")
        self.assertIn(result["opponent_ai_difficulty"]["resolved"], ("easy", "normal", "hard"))
        self.assertFalse(result["opponent_ai_difficulty"]["hidden_player_setup_or_race_data_read"])


if __name__ == "__main__":
    unittest.main()
