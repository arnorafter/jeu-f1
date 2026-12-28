import unittest

from V264.f1_v117_input_manifest_v264 import build_v117_input_manifest_v264


class V117InputManifestV264Tests(unittest.TestCase):
    def test_lists_every_driver_and_round_input_without_fabricated_values(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["driver_count"], 18)
        self.assertEqual(manifest["team_count"], 6)
        self.assertEqual(manifest["grand_prix_count"], 18)
        self.assertEqual(len(manifest["drivers"]), 18)
        self.assertEqual(len(manifest["rounds"]), 18)
        self.assertFalse(manifest["ready_for_simulation"])
        self.assertFalse(manifest["simulation_started"])
        self.assertEqual(manifest["generation_policy"], "explicit_sources_only_no_unapproved_defaults")
        self.assertEqual(manifest["unresolved_field_instances"], 18)
        self.assertEqual(manifest["resolved_strategy_field_instances"], 36)
        self.assertEqual(manifest["status_counts"]["optional_no_deployment"], 18)
        self.assertEqual(manifest["status_counts"]["engine_default"], 36)
        for driver in manifest["drivers"]:
            self.assertEqual(len(driver["fields"]), 6)
            self.assertTrue(driver["driver"])
            self.assertTrue(driver["team"])
            for field in driver["fields"]:
                if field["status"] == "engine_default":
                    self.assertEqual(field["value_scope"], "existing_engine_default_when_input_omitted")
                elif field["key"] == "weekend_tyre_inventory":
                    self.assertEqual(field["status"], "available")
                    self.assertEqual(field["value"], {
                        "slick_total": 6, "slick_practice_reserved": 2,
                        "slick_race_available": 4, "intermediate": 3, "wet": 3,
                    })
                    self.assertEqual(field["value_scope"], "weekend_inventory_not_physics_availability")
                else:
                    self.assertNotIn("value", field)
        for gp in manifest["rounds"]:
            self.assertEqual(len(gp["fields"]), 10)
            self.assertTrue(gp["gp"])
            geometry = next(field for field in gp["fields"] if field["key"] == "lap_length_km")
            self.assertIsInstance(geometry["value"], (int, float))
            self.assertEqual(geometry["value_unit"], "km")
            self.assertEqual(geometry["value_scope"], "geometry_only_not_race_calibration")
            chrono = next(field for field in gp["fields"] if field["key"] == "base_lap_time_s")
            self.assertEqual(chrono["status"], "available")
            self.assertGreater(chrono["value"], 0)
            self.assertEqual(chrono["value_unit"], "s")
            self.assertEqual(chrono["value_scope"], "neutral_circuit_base_before_v120_vehicle_gain")
            laps = next(field for field in gp["fields"] if field["key"] == "race_laps")
            self.assertIsInstance(laps["value"], int)
            self.assertGreater(laps["reference_race_distance_km"], 0)
            self.assertIn(laps["reference_year"], (2019, 2020, 2025, 2026))
            self.assertTrue(laps["source_url"].startswith("https://"))
            self.assertTrue(all("value" not in field for field in gp["fields"] if field["key"] not in ("lap_length_km", "race_laps", "base_lap_time_s", "air_temp_c", "track_temp_c")))

    def test_v291_pit_evidence_is_visible_but_never_misbound_as_net_loss(self):
        manifest = build_v117_input_manifest_v264()
        evidence_rows = []
        for gp in manifest["rounds"]:
            field = next(item for item in gp["fields"] if item["key"] == "pit_lane_loss_s")
            self.assertEqual(field["status"], "missing_approved_source")
            self.assertNotIn("value", field)
            evidence = field["evidence"]
            self.assertEqual(evidence["reference"], "V291")
            self.assertFalse(evidence["usable_as_pit_lane_loss"])
            self.assertGreater(evidence["pit_lane_total_duration_s"], 0)
            self.assertGreaterEqual(evidence["sample_count"], 1)
            self.assertTrue(evidence["source_url"].startswith("https://"))
            evidence_rows.append(evidence)
        self.assertEqual(len(evidence_rows), 18)
        self.assertEqual(sum(row["status"] == "transit_available" for row in evidence_rows), 16)
        self.assertEqual(sum(row["status"] == "total_only" for row in evidence_rows), 2)
        for row in evidence_rows:
            if row["status"] == "total_only":
                self.assertIsNone(row["pit_lane_transit_s"])
                self.assertIsNone(row["pit_stop_stationary_s"])
            else:
                self.assertGreater(row["pit_lane_transit_s"], 0)
                self.assertGreater(row["pit_stop_stationary_s"], 0)
        self.assertEqual(manifest["unresolved_field_instances"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_v293_2025_stationary_adjusted_candidates_are_visible_but_unapproved(self):
        manifest = build_v117_input_manifest_v264()
        candidates = []
        missing = []
        for gp in manifest["rounds"]:
            field = next(item for item in gp["fields"] if item["key"] == "pit_lane_loss_s")
            crosscheck = field["evidence"]["candidate_crosscheck"]
            historical = field["evidence"]["historical_gross_only"]
            self.assertFalse(crosscheck["usable_as_pit_lane_loss"])
            if gp["gp"] in ("Hockenheim", "Nürburgring"):
                self.assertIsNotNone(historical)
                self.assertFalse(historical["usable_as_pit_lane_loss"])
                self.assertEqual(historical["status"], "gross_only_historical_no_stationary")
                self.assertGreater(historical["gross_excess_including_stationary_s"], 0)
            else:
                self.assertIsNone(historical)
            if crosscheck["candidate_pit_lane_loss_s"] is None:
                missing.append(gp["gp"])
                self.assertEqual(crosscheck["status"], "no_2025_event_at_historical_venue")
            else:
                candidates.append(crosscheck)
                self.assertEqual(crosscheck["reference"], "V293")
                self.assertEqual(crosscheck["reference_year"], 2025)
                self.assertGreater(crosscheck["candidate_pit_lane_loss_s"], 0)
                self.assertGreaterEqual(crosscheck["stationary_available_count"], 1)
                self.assertTrue(crosscheck["source_url"].startswith("https://"))
        self.assertEqual(len(candidates), 16)
        self.assertEqual(set(missing), {"Hockenheim", "Nürburgring"})
        self.assertEqual(manifest["unresolved_field_instances"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_v290_weather_is_available_and_sourced_for_all_18_rounds(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["unresolved_field_instances"], 18)
        for gp in manifest["rounds"]:
            for key in ("air_temp_c", "track_temp_c"):
                field = next(item for item in gp["fields"] if item["key"] == key)
                self.assertEqual(field["status"], "available")
                self.assertIsInstance(field["value"], (int, float))
                self.assertEqual(field["value_unit"], "°C")
                self.assertEqual(field["session"], "R")
                self.assertGreaterEqual(field["sample_count"], 1)
                self.assertTrue(field["source_url"].startswith("https://"))
                self.assertIn(field["reference_year"], (2019, 2020, 2025, 2026))
        hockenheim = next(row for row in manifest["rounds"] if row["gp"] == "Hockenheim")
        self.assertEqual(next(x for x in hockenheim["fields"] if x["key"] == "air_temp_c")["value"], 22.0)
        eifel = next(row for row in manifest["rounds"] if row["gp"] == "Nürburgring")
        self.assertEqual(next(x for x in eifel["fields"] if x["key"] == "track_temp_c")["value"], 17.0)

    def test_validated_weekend_tyre_inventory_is_visible_for_all_18_drivers(self):
        manifest = build_v117_input_manifest_v264()
        for driver in manifest["drivers"]:
            field = next(item for item in driver["fields"] if item["key"] == "weekend_tyre_inventory")
            self.assertEqual(field["value"]["slick_total"], 6)
            self.assertEqual(field["value"]["slick_practice_reserved"], 2)
            self.assertEqual(field["value"]["slick_race_available"], 4)
            self.assertEqual(field["value"]["intermediate"], 3)
            self.assertEqual(field["value"]["wet"], 3)
            self.assertIn("physique n'est pas encore intégrée", field["detail"])
        self.assertFalse(manifest["ready_for_simulation"])

    def test_crew_and_pace_are_resolved_by_existing_v91_engine_defaults(self):
        manifest = build_v117_input_manifest_v264()
        fields = {field["key"]: field for field in manifest["driver_fields"]}
        self.assertEqual(fields["crew_skill"]["status"], "engine_default")
        self.assertEqual(fields["crew_skill"]["value"], 70)
        self.assertEqual(fields["pace_variation_s"]["status"], "engine_default")
        self.assertEqual(fields["pace_variation_s"]["value"], 0.0)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_race_fuel_is_calculated_by_v282_per_driver_and_gp(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["driver_fields"] if item["key"] == "initial_fuel_kg")
        self.assertEqual(field["status"], "launcher_calculation")
        self.assertIn("V282", field["source"])
        self.assertIn("tactics", field["source"])
        self.assertIn("deux tours de réserve", field["detail"])
        self.assertFalse(manifest["ready_for_simulation"])

    def test_each_round_exposes_geometry_length_without_inventing_race_distance(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "lap_length_km")
        self.assertEqual(field["status"], "available")
        self.assertIn("V115", field["source"])
        self.assertIn("ne définit pas le nombre de tours", field["detail"])
        self.assertEqual(manifest["grand_prix_count"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_v272_official_race_laps_are_available_for_all_18_gps(self):
        manifest = build_v117_input_manifest_v264()
        laps = [next(field for field in gp["fields"] if field["key"] == "race_laps")
                for gp in manifest["rounds"]]
        self.assertEqual(len(laps), 18)
        self.assertTrue(all(field["status"] == "available" for field in laps))
        self.assertTrue(all(type(field["value"]) is int for field in laps))
        self.assertTrue(all(field["source_url"].startswith("https://") for field in laps))

    def test_circuit_base_chrono_is_available_without_external_vehicle_specs(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "base_lap_time_s")
        self.assertEqual(field["status"], "available")
        self.assertIn("V132", field["source"])
        self.assertIn("V120", field["detail"])
        self.assertEqual(manifest["grand_prix_count"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_seed_is_the_only_auto_assignable_round_field(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 18)
        seed_field = next(field for field in manifest["round_fields"] if field["key"] == "seed")
        self.assertEqual(seed_field["status"], "auto_assignable")

    def test_tyre_strategy_fields_are_resolved_by_player_input_and_v287_provider(self):
        manifest = build_v117_input_manifest_v264()
        starting = next(field for field in manifest["driver_fields"] if field["key"] == "starting_compound")
        pit_plans = next(field for field in manifest["round_fields"] if field["key"] == "pit_plans")
        self.assertEqual(starting["status"], "player_input_and_ai_policy")
        self.assertIn("V285/V286", starting["source"])
        self.assertIn("V287", starting["source"])
        self.assertEqual(pit_plans["status"], "launcher_strategy_binding")
        self.assertIn("V286", pit_plans["source"])
        self.assertIn("V284/V94", pit_plans["source"])
        self.assertEqual(manifest["resolved_strategy_field_instances"], 36)
        self.assertEqual(manifest["unresolved_field_instances"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_safety_car_is_optional_when_no_deployment_occurs(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "safety_car")
        self.assertEqual(field["status"], "optional_no_deployment")
        self.assertIn("accepte explicitement null", field["source"])
        self.assertIn("politique d'incidents dynamique", field["detail"])
        self.assertEqual(manifest["unresolved_field_instances"], 18)
        self.assertEqual(manifest["resolved_strategy_field_instances"], 36)


if __name__ == "__main__":
    unittest.main(verbosity=2)
