import unittest
from V180.fetch_qualifying_telemetry_v180_1 import (
    match_target, session_label, TARGETS, select_reference_laps_v180,
)


class V180SessionMatchingTests(unittest.TestCase):
    def test_austin_is_not_matched_from_country_only(self):
        miami = {
            "meeting_name": "Miami Grand Prix",
            "location": "Miami",
            "country_name": "United States",
            "circuit_short_name": "Miami",
        }
        self.assertIsNone(match_target(miami))

    def test_real_austin_is_matched(self):
        austin = {
            "meeting_name": "United States Grand Prix",
            "location": "Austin",
            "country_name": "United States",
            "circuit_short_name": "americas",
        }
        self.assertEqual(match_target(austin), "Austin")

    def test_session_label_falls_back_to_real_openf1_metadata(self):
        session = {"circuit_short_name": "Yas Marina Circuit", "location": "Yas Island"}
        self.assertEqual(session_label(session), "Yas Marina Circuit — Yas Island")

    def test_session_label_prefers_official_meeting_name(self):
        session = {"meeting_name": "Australian Grand Prix", "circuit_short_name": "Albert Park"}
        self.assertEqual(session_label(session), "Australian Grand Prix")

    def test_exact_v140_dry_lap_references_are_selected_for_brazil(self):
        laps = [
            {"driver_number": 81, "lap_number": 14, "lap_duration": 85.179, "date_start": "2024-11-03T11:09:13.434000+00:00", "is_pit_out_lap": False},
            {"driver_number": 63, "lap_number": 16, "lap_duration": 86.307, "date_start": "2024-11-03T11:10:28.145000+00:00", "is_pit_out_lap": False},
            {"driver_number": 18, "lap_number": 15, "lap_duration": 86.910, "date_start": "2024-11-03T11:10:31.828000+00:00", "is_pit_out_lap": False},
            {"driver_number": 1, "lap_number": 13, "lap_duration": 87.771, "date_start": "2024-11-03T11:06:30.354000+00:00", "is_pit_out_lap": False},
            {"driver_number": 30, "lap_number": 17, "lap_duration": 88.130, "date_start": "2024-11-03T11:10:19.460000+00:00", "is_pit_out_lap": False},
            {"driver_number": 11, "lap_number": 12, "lap_duration": 88.158, "date_start": "2024-11-03T11:05:48.730000+00:00", "is_pit_out_lap": False},
            {"driver_number": 4, "lap_number": 32, "lap_duration": 83.405, "date_start": "2024-11-03T11:12:00+00:00", "is_pit_out_lap": False},
        ]
        selected = select_reference_laps_v180("Brazil", laps)
        self.assertEqual(
            {(row["driver_number"], row["lap_number"]) for row in selected},
            {(81, 14), (63, 16), (18, 15), (1, 13), (30, 17), (11, 12)},
        )
        self.assertTrue(all("_derived_date_end" in row for row in selected))

    def test_missing_v140_dry_lap_aborts_instead_of_substituting(self):
        with self.assertRaises(RuntimeError):
            select_reference_laps_v180("Brazil", [
                {"driver_number": 4, "lap_number": 32, "lap_duration": 83.405,
                 "date_start": "2024-11-03T11:12:00+00:00", "is_pit_out_lap": False},
            ])

    def test_thirteen_target_circuits_including_monza(self):
        self.assertEqual(len(TARGETS), 13)

    def test_known_2024_meetings_match(self):
        fixtures = [
            ({"meeting_name":"Abu Dhabi Grand Prix","location":"Abu Dhabi","circuit_short_name":"yas_marina"},"Abu Dhabi"),
            ({"meeting_name":"Mexico City Grand Prix","location":"Mexico City","circuit_short_name":"rodriguez"},"Mexico"),
            ({"meeting_name":"Canadian Grand Prix","location":"Montreal","circuit_short_name":"villeneuve"},"Canada"),
            ({"meeting_name":"São Paulo Grand Prix","location":"São Paulo","circuit_short_name":"interlagos"},"Brazil"),
            ({"meeting_name":"Australian Grand Prix","location":"Melbourne","circuit_short_name":"albert_park"},"Australia"),
            ({"meeting_name":"Italian Grand Prix","location":"Monza","circuit_short_name":"monza"},"Monza"),
            ({"meeting_name":"Emilia Romagna Grand Prix","location":"Imola","circuit_short_name":"imola"},"Imola"),
            ({"meeting_name":"Spanish Grand Prix","location":"Montmelo","circuit_short_name":"catalunya"},"Barcelona"),
            ({"meeting_name":"Austrian Grand Prix","location":"Spielberg","circuit_short_name":"red_bull_ring"},"Austria"),
            ({"meeting_name":"Dutch Grand Prix","location":"Zandvoort","circuit_short_name":"zandvoort"},"Zandvoort"),
            ({"meeting_name":"Japanese Grand Prix","location":"Suzuka","circuit_short_name":"suzuka"},"Japan"),
            ({"meeting_name":"Chinese Grand Prix","location":"Shanghai","circuit_short_name":"shanghai"},"China"),
        ]
        for session, expected in fixtures:
            with self.subTest(expected=expected):
                self.assertEqual(match_target(session), expected)


if __name__ == "__main__":
    unittest.main()
