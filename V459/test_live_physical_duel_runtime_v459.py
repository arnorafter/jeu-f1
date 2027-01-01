import unittest

from V459.live_physical_duel_runtime_v459 import generate_live_physical_duel_audits_v459


class LivePhysicalDuelRuntimeV459Tests(unittest.TestCase):
    def make_inputs(self):
        ids = [f"CAR-{i:02d}" for i in range(1, 19)]
        dynamics = {
            car_id: {
                "max_accel_mps2": 8.0, "max_brake_mps2": 12.0,
                "max_speed_kmh": 300.0, "response_s": 0.35,
                "initial_speed_kmh": 120.0,
                "initial_distance_m": 100.0 + index * 100.0,
            }
            for index, car_id in enumerate(ids)
        }
        targets = {car_id: [[0.0, 0.0], [1.0, 0.0]] for car_id in ids}
        caps = {car_id: 1.0 for car_id in ids}
        evidence = {
            field: {
                "source_name": "Reviewed team technical specification",
                "source_url": "https://example.com/technical-specification",
                "source_date": "2026-01-01", "checked_on": "2026-12-01",
                "reviewer": "independent-review", "unit": "m",
            }
            for field in (
                "vehicle_length_m", "vehicle_width_m",
                "wheelbase_m", "axle_track_width_m",
            )
        }
        dimensions = {
            car_id: {
                "approval_status": "APPROVED_FOR_RUNTIME",
                "vehicle_length_m": 4.5, "vehicle_width_m": 2.0,
                "wheelbase_m": 3.2, "axle_track_width_m": 1.6,
                "evidence": evidence,
            }
            for car_id in ids
        }
        return ids, {
            "circuit_length_m": 5790.201867,
            "track_speed_profile": [[0.0, 300.0], [1000.0, 300.0], [3000.0, 300.0]],
            "car_dynamics_by_id": dynamics,
            "duration_s": 0.1, "dt_s": 0.05,
            "lateral_targets_by_car": targets,
            "max_lateral_speed_mps_by_car": caps,
            "active_duels": [["CAR-01", "CAR-02"]],
            "vehicle_dimensions_by_car": dimensions,
        }

    def test_builds_timestamped_four_wheel_audit_from_explicit_inputs(self):
        ids, inputs = self.make_inputs()
        audits = generate_live_physical_duel_audits_v459(
            "Monza", inputs, known_car_ids=ids,
        )
        self.assertEqual(len(audits), 1)
        self.assertIn(audits[0]["status"], ("PASS", "FAIL_TWO_OR_MORE_WHEELS_OUT"))
        self.assertGreaterEqual(audits[0]["checked_timestamps"], 2)
        self.assertEqual(audits[0]["provenance"], "V459_V161_V377_V454_V451_V448")

    def test_refuses_overlapping_duels_in_same_audit_window(self):
        ids, inputs = self.make_inputs()
        inputs["active_duels"] = [["CAR-01", "CAR-02"], ["CAR-01", "CAR-03"]]
        with self.assertRaisesRegex(ValueError, "independent two-car duels only"):
            generate_live_physical_duel_audits_v459("Monza", inputs, known_car_ids=ids)

    def test_refuses_unapproved_or_missing_vehicle_dimensions(self):
        ids, inputs = self.make_inputs()
        inputs["vehicle_dimensions_by_car"]["CAR-01"]["approval_status"] = "SOURCE_REVIEW_REQUIRED"
        with self.assertRaisesRegex(ValueError, "not approved"):
            generate_live_physical_duel_audits_v459("Monza", inputs, known_car_ids=ids)

    def test_refuses_unapproved_track_geometry(self):
        ids, inputs = self.make_inputs()
        with self.assertRaisesRegex(ValueError, "refuses"):
            generate_live_physical_duel_audits_v459("Canada", inputs, known_car_ids=ids)


if __name__ == "__main__":
    unittest.main()
