import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V272.official_race_distance_reference_v272 import build_official_race_distance_reference_v272, get_official_race_distance_v272

class OfficialRaceDistanceReferenceV272Tests(unittest.TestCase):
    def test_all_18_gps_have_documented_laps_and_distance(self):
        rows = build_official_race_distance_reference_v272()
        self.assertEqual(tuple(x["gp"] for x in rows), OFFICIAL_GPS)
        self.assertEqual(len(rows), 18)
        self.assertTrue(all(x["race_laps"] > 0 and x["race_distance_km"] > 0 for x in rows))
        self.assertTrue(all(x["source_url"].startswith("https://") for x in rows))

    def test_german_venues_use_their_own_latest_actual_editions(self):
        rows = {x["gp"]: x for x in build_official_race_distance_reference_v272()}
        self.assertEqual((rows["Hockenheim"]["reference_year"], rows["Hockenheim"]["race_laps"]), (2019, 67))
        self.assertEqual((rows["Nürburgring"]["reference_year"], rows["Nürburgring"]["race_laps"]), (2020, 60))

    def test_imola_and_bahrain_use_latest_actual_venue_editions(self):
        self.assertEqual(get_official_race_distance_v272("Imola")["reference_year"], 2025)
        self.assertEqual(get_official_race_distance_v272("Bahreïn")["reference_year"], 2025)

    def test_unknown_gp_rejected(self):
        with self.assertRaises(ValueError):
            get_official_race_distance_v272("Monaco")

if __name__ == "__main__":
    unittest.main(verbosity=2)
