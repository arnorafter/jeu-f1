import unittest

from V352.german_weather_calibration_v352 import (
    GERMAN_RAIN_PRIORS,
    GermanWeatherCalibrationErrorV352,
    generate_german_race_weather_v352,
)


class GermanWeatherCalibrationV352Tests(unittest.TestCase):
    def test_sourced_priors_keep_dry_as_the_more_likely_outcome(self):
        for gp, prior in GERMAN_RAIN_PRIORS.items():
            self.assertGreater(prior["dry_day_probability_pct"], prior["wet_day_probability_pct"])
            self.assertAlmostEqual(
                prior["dry_day_probability_pct"] + prior["wet_day_probability_pct"], 100.0
            )
            self.assertTrue(prior["source_url"].startswith("https://"))

    def test_hockenheim_july_and_nurburgring_autumn_priors(self):
        self.assertEqual(GERMAN_RAIN_PRIORS["Hockenheim"]["wet_day_probability_pct"], 32.0)
        self.assertEqual(GERMAN_RAIN_PRIORS["Nürburgring"]["wet_day_probability_pct"], 27.0)
        self.assertEqual(GERMAN_RAIN_PRIORS["Hockenheim"]["reference_month"], 7)
        self.assertEqual(GERMAN_RAIN_PRIORS["Nürburgring"]["reference_month"], 10)

    def test_seeded_generation_is_reproducible(self):
        for gp in GERMAN_RAIN_PRIORS:
            first = generate_german_race_weather_v352(gp, 60, "stable-seed")
            second = generate_german_race_weather_v352(gp, 60, "stable-seed")
            self.assertEqual(first, second)
            self.assertEqual(first["version"], "V352")
            self.assertEqual(first["race_laps"], 60)

    def test_metadata_preserves_probability_and_research_guardrails(self):
        for gp, prior in GERMAN_RAIN_PRIORS.items():
            result = generate_german_race_weather_v352(gp, 60, 2026)
            self.assertEqual(result["rain_scenario_probability"]["wet_pct"], prior["wet_day_probability_pct"])
            self.assertEqual(result["rain_scenario_probability"]["dry_pct"], prior["dry_day_probability_pct"])
            self.assertTrue(result["research_only"])
            self.assertFalse(result["V292_profile_mutated_at_runtime"])
            self.assertFalse(result["production_race_engine_modified"])
            self.assertFalse(result["historical_observation"])

    def test_rejects_unknown_circuit_and_invalid_seed(self):
        with self.assertRaises(GermanWeatherCalibrationErrorV352):
            generate_german_race_weather_v352("Monza", 60, 1)
        with self.assertRaises(GermanWeatherCalibrationErrorV352):
            generate_german_race_weather_v352("Hockenheim", 60, "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
