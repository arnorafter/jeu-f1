import unittest

from V344.wet_weather_research_v344 import (
    WetWeatherResearchErrorV344,
    TrackWaterStateV344,
    WeatherLapV344,
    assess_compounds_v344,
    simulate_wet_weather_scenario_v344,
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

    def test_scenario_rejects_rainfall_intensity_conflict(self):
        with self.assertRaisesRegex(WetWeatherResearchErrorV344, "conflicts"):
            simulate_wet_weather_scenario_v344(
                "Belgique", seed=1, race_laps=4,
                rain_intensity_by_lap={1: 0, 2: 0, 3: 0, 4: 0},
            )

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


if __name__ == "__main__":
    unittest.main()
