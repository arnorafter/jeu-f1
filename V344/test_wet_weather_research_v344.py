import unittest

from V344.wet_weather_research_v344 import (
    WetWeatherResearchErrorV344,
    TrackWaterStateV344,
    WeatherLapV344,
    assess_compounds_v344,
    simulate_wet_weather_scenario_v344,
    build_official_season_wet_scenarios_v344,
)


class WetWeatherResearchV344Tests(unittest.TestCase):
    def test_archived_research_model_prefers_slick_in_dry_conditions(self):
        rows = assess_compounds_v344(0.0, 28.0)
        ranks = {row["compound"]: row["research_rank"] for row in rows}
        self.assertLess(ranks["Soft"], ranks["Wet"])

    def test_archived_research_model_prefers_wet_in_heavy_water(self):
        rows = assess_compounds_v344(1.0, 22.0)
        ranks = {row["compound"]: row["research_rank"] for row in rows}
        self.assertLess(ranks["Wet"], ranks["Soft"])

    def test_intermediate_has_middle_water_window(self):
        low = {r["compound"]: r["research_rank"] for r in assess_compounds_v344(0.05, 25)}
        mid = {r["compound"]: r["research_rank"] for r in assess_compounds_v344(0.4, 25)}
        high = {r["compound"]: r["research_rank"] for r in assess_compounds_v344(0.95, 25)}
        self.assertLess(mid["Intermediate"], low["Intermediate"])
        self.assertLess(mid["Intermediate"], high["Intermediate"])

    def test_water_accumulates_in_rain_and_drains_in_dry_weather(self):
        state = TrackWaterStateV344()
        first = state.advance(WeatherLapV344(0.8, 15))
        second = state.advance(WeatherLapV344(0.8, 15))
        self.assertGreater(second, first)
        drying = state.advance(WeatherLapV344(0.0, 40, wind_drying=1.0))
        self.assertLess(drying, second)

    def test_invalid_rain_and_water_are_rejected(self):
        with self.assertRaises(WetWeatherResearchErrorV344):
            WeatherLapV344(1.2, 20).validate()
        with self.assertRaises(WetWeatherResearchErrorV344):
            assess_compounds_v344(-0.1, 20)

    def test_explicit_rain_schedule_is_authoritative_over_generated_rain(self):
        result = simulate_wet_weather_scenario_v344(
            "Belgique", seed=1, race_laps=4,
            rain_intensity_by_lap={1: 0, 2: 0.6, 3: 0.6, 4: 0},
        )
        self.assertEqual(
            [row["rainfall"] for row in result["laps"]],
            ["NONE", "RAIN", "RAIN", "NONE"],
        )
        self.assertIn("v292_generated_rainfall", result["laps"][1])

    def test_scenario_is_deterministic_and_keeps_research_status(self):
        rain = {1: 0.0, 2: 0.6, 3: 0.6, 4: 0.0, 5: 0.0}
        a = simulate_wet_weather_scenario_v344(
            "Belgique", seed=2027, race_laps=5, rain_intensity_by_lap=rain
        )
        b = simulate_wet_weather_scenario_v344(
            "Belgique", seed=2027, race_laps=5, rain_intensity_by_lap=rain
        )
        self.assertEqual(a, b)
        self.assertFalse(a["research_coefficients_promoted_to_game_rules"])
        self.assertFalse(a["production_race_engine_modified"])
        self.assertEqual(len(a["laps"]), 5)

    def test_scenario_keeps_rainfall_and_retained_water_distinct(self):
        result = simulate_wet_weather_scenario_v344(
            "Belgique", seed=2027, race_laps=5,
            rain_intensity_by_lap={1: 0.0, 2: 0.8, 3: 0.8, 4: 0.0, 5: 0.0},
        )
        dry_lap_after_rain = result["laps"][3]
        self.assertEqual(dry_lap_after_rain["rainfall"], "NONE")
        self.assertGreater(dry_lap_after_rain["research_water_state"], 0)

    def test_invalid_scenario_mapping_is_rejected(self):
        with self.assertRaises(WetWeatherResearchErrorV344):
            simulate_wet_weather_scenario_v344(
                "Belgique", seed=1, race_laps=3,
                rain_intensity_by_lap={1: 0.5, 2: 0.5},
            )


    def test_builds_deterministic_matrix_for_all_18_official_gps(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        result = build_official_season_wet_scenarios_v344(
            seed=3442026,
            race_laps_by_gp={gp: 12 for gp in OFFICIAL_GPS},
            rain_intensity_by_gp={gp: 0.6 for gp in OFFICIAL_GPS},
        )
        self.assertEqual(result["completed_gp_count"], 18)
        self.assertEqual(tuple(result["official_gp_order"]), OFFICIAL_GPS)
        self.assertEqual(set(result["scenarios_by_gp"]), set(OFFICIAL_GPS))
        self.assertTrue(all(row["lap_count"] == 12 for row in result["scenarios_by_gp"].values()))
        self.assertFalse(result["research_coefficients_promoted_to_game_rules"])
        self.assertFalse(result["production_race_engine_modified"])

    def test_official_season_matrix_rejects_missing_grand_prix(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        laps = {gp: 12 for gp in OFFICIAL_GPS[:-1]}
        rain = {gp: 0.6 for gp in OFFICIAL_GPS}
        with self.assertRaisesRegex(WetWeatherResearchErrorV344, "exactly the 18"):
            build_official_season_wet_scenarios_v344(
                seed=1, race_laps_by_gp=laps, rain_intensity_by_gp=rain
            )


    def test_explicit_incomplete_wind_schedule_is_rejected(self):
        with self.assertRaisesRegex(WetWeatherResearchErrorV344, "wind drying"):
            simulate_wet_weather_scenario_v344(
                "Belgique", seed=1, race_laps=2,
                rain_intensity_by_lap={1: 0.0, 2: 0.0},
                wind_drying_by_lap={},
            )


    def test_explicit_incomplete_drainage_map_is_rejected(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        with self.assertRaisesRegex(WetWeatherResearchErrorV344, "circuit_drainage"):
            build_official_season_wet_scenarios_v344(
                seed=1,
                race_laps_by_gp={gp: 4 for gp in OFFICIAL_GPS},
                rain_intensity_by_gp={gp: 0.5 for gp in OFFICIAL_GPS},
                circuit_drainage_by_gp={},
            )


    def test_extremely_large_numeric_inputs_are_rejected_cleanly(self):
        with self.assertRaises(WetWeatherResearchErrorV344):
            WeatherLapV344(10 ** 10000, 20).validate()
        with self.assertRaises(WetWeatherResearchErrorV344):
            assess_compounds_v344(10 ** 10000, 20)
        with self.assertRaises(WetWeatherResearchErrorV344):
            simulate_wet_weather_scenario_v344(
                "Belgique", seed=1, race_laps=1,
                rain_intensity_by_lap={1: 10 ** 10000},
            )


    def test_scenario_reports_cross_model_window_alignment_as_diagnostic(self):
        result = simulate_wet_weather_scenario_v344(
            "Belgique", seed=2027, race_laps=5,
            rain_intensity_by_lap={1: 0.0, 2: 0.8, 3: 0.8, 4: 0.0, 5: 0.0},
        )
        self.assertGreaterEqual(result["cross_model_alignment_pct"], 0)
        self.assertLessEqual(result["cross_model_alignment_pct"], 100)
        self.assertEqual(
            result["cross_model_aligned_lap_count"],
            sum(row["cross_model_window_alignment"] == "ALIGNED" for row in result["laps"]),
        )
        self.assertIn("Diagnostic only", result["cross_model_alignment_note"])


if __name__ == "__main__":
    unittest.main()
