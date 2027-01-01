import unittest

from f1_intralap_window_detector_v92 import load_windows_v92
from V158.f1_runtime_progress_recorder_v158 import RuntimeCarStateV158, RuntimeSnapshotV158
from V465.live_duel_presence_ingress_v465 import LiveDuelPresenceIngressV465, WINDOWS_PATH

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


class LiveDuelPresenceIngressV465Tests(unittest.TestCase):
    def make_ingress(self, circuit="Bahreïn"):
        published = []
        ingress = LiveDuelPresenceIngressV465(
            "SESSION-465", circuit, 6000.0, CAR_IDS,
            lambda sid, crossings: published.append((sid, tuple(crossings)))
            or {"accepted": len(crossings)},
        )
        return ingress, published

    def snapshot(self, timestamp, distances):
        rows = tuple(
            RuntimeCarStateV158(
                car_id, 1, distances.get(car_id, 100.0 + index * 2.0 + timestamp),
                180.0, 70.0, 0.0, 0.0,
            )
            for index, car_id in enumerate(CAR_IDS)
        )
        return RuntimeSnapshotV158(timestamp, rows)

    def test_existing_catalogue_covers_all_18_circuits(self):
        windows = load_windows_v92(WINDOWS_PATH)
        eligible = {window.circuit for window in windows if window.race_eligible}
        self.assertEqual(len(eligible), 18)
        for circuit in eligible:
            ingress, _ = self.make_ingress(circuit)
            self.assertEqual(ingress.window.circuit, circuit)

    def test_maps_official_calendar_aliases_to_existing_v92_windows(self):
        australia, _ = self.make_ingress("Australia")
        brazil, _ = self.make_ingress("Brazil")
        self.assertEqual(australia.window.circuit, "Australie")
        self.assertEqual(brazil.window.circuit, "Brésil")

    def test_detects_duel_presence_without_deciding_overtake_success(self):
        ingress, published = self.make_ingress()
        entry = ingress.window.entry_distance_m
        ingress.record_snapshot(self.snapshot(1.0, {
            "CAR-01": entry - 20.0, "CAR-02": entry - 100.0,
        }))
        ingress.record_snapshot(self.snapshot(1.5, {
            "CAR-01": entry + 30.0, "CAR-02": entry - 20.0,
        }))
        result = ingress.record_rows_and_detect(2.0, [
            {
                "car_id": car_id, "lap": 1,
                "distance_m": entry + 30.0 if car_id == "CAR-02" else entry + 40.0 if car_id == "CAR-01" else 120.0 + i,
                "speed_kmh": 180.0, "throttle_pct": 70.0, "brake_pct": 0.0,
                "lateral_error_m": 0.0,
            }
            for i, car_id in enumerate(CAR_IDS)
        ], race_laps=1)
        self.assertEqual(result["duels_detected"], 1)
        self.assertEqual(result["duels_published"], 1)
        self.assertFalse(result["outcomes_resolved"])
        self.assertFalse(result["success_calculator_modified"])
        crossing = published[0][1][0]
        self.assertEqual(crossing.attacker_car_id, "CAR-02")
        self.assertEqual(crossing.defender_car_id, "CAR-01")
        self.assertFalse(hasattr(crossing, "outcome"))

    def test_no_close_pair_produces_no_duel(self):
        ingress, published = self.make_ingress()
        entry = ingress.window.entry_distance_m
        ingress.record_snapshot(self.snapshot(1.0, {
            "CAR-01": entry - 100.0, "CAR-02": entry - 300.0,
        }))
        result = ingress.record_rows_and_detect(1.5, [
            {
                "car_id": car_id, "lap": 1,
                "distance_m": (
                    entry + 20.0 if car_id == "CAR-01"
                    else entry - 200.0 if car_id == "CAR-02"
                    else 110.0 + i * 2.0
                ),
                "speed_kmh": 180.0,
            }
            for i, car_id in enumerate(CAR_IDS)
        ], race_laps=1)
        self.assertEqual(result["duels_detected"], 0)
        self.assertEqual(published, [])

    def test_duplicate_detection_is_published_only_once(self):
        ingress, published = self.make_ingress()
        entry = ingress.window.entry_distance_m
        ingress.record_snapshot(self.snapshot(1.0, {
            "CAR-01": entry - 20.0, "CAR-02": entry - 100.0,
        }))
        ingress.record_snapshot(self.snapshot(1.5, {
            "CAR-01": entry + 30.0, "CAR-02": entry - 20.0,
        }))
        ingress.record_snapshot(self.snapshot(2.0, {
            "CAR-01": entry + 80.0, "CAR-02": entry + 30.0,
        }))
        first = ingress.detect_and_publish(race_laps=1)
        second = ingress.detect_and_publish(race_laps=1)
        self.assertEqual(first["duels_detected"], 1)
        self.assertEqual(second["duels_detected"], 0)
        self.assertEqual(len(published), 1)

    def test_scans_only_after_window_entry_and_stops_after_field_passes(self):
        ingress, published = self.make_ingress()
        entry = ingress.window.entry_distance_m
        below = {
            car_id: entry - 100.0 + index * 0.1
            for index, car_id in enumerate(CAR_IDS)
        }
        above = {
            car_id: entry + 100.0 + index * 0.1
            for index, car_id in enumerate(CAR_IDS)
        }
        ingress.record_rows_and_detect(1.0, [
            {"car_id": car_id, "lap": 1, "distance_m": below[car_id], "speed_kmh": 180.0}
            for car_id in CAR_IDS
        ], race_laps=1)
        self.assertEqual(ingress._last_scan_timestamp_s, -1.0)
        first = ingress.record_rows_and_detect(1.5, [
            {"car_id": car_id, "lap": 1, "distance_m": above[car_id], "speed_kmh": 180.0}
            for car_id in CAR_IDS
        ], race_laps=1)
        self.assertIn(1, ingress._completed_laps)
        self.assertGreaterEqual(first["duels_detected"], 0)
        second = ingress.record_rows_and_detect(2.0, [
            {"car_id": car_id, "lap": 1, "distance_m": above[car_id] + 10.0, "speed_kmh": 180.0}
            for car_id in CAR_IDS
        ], race_laps=1)
        self.assertEqual(second["duels_detected"], 0)
        self.assertEqual(len(published), 1)

    def test_rejects_circuit_without_existing_window(self):
        with self.assertRaisesRegex(ValueError, "exactly one existing eligible"):
            self.make_ingress("Circuit inconnu")

    def test_rejects_invalid_car_grid(self):
        with self.assertRaisesRegex(ValueError, "exactly 18 unique"):
            LiveDuelPresenceIngressV465(
                "SESSION", "Bahreïn", 6000.0, CAR_IDS[:-1],
                lambda sid, crossings: {"accepted": 0},
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
