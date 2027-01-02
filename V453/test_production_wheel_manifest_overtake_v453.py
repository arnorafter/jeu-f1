"""V453 integration-gate tests. All evidence records here are synthetic QA fixtures."""
import unittest
from unittest.mock import patch

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450
from V453.production_wheel_manifest_overtake_v453 import run_production_manifest_overtake_v453

IDS = tuple(f"C{i:02d}" for i in range(18))


def records():
    return tuple(
        VehicleWheelGeometryEvidenceV450(
            car_id, 4.5 + i * 0.01, 1.8 + i * 0.01,
            "Synthetic QA fixture", f"fixture-{car_id}.json", "QA-only",
            f"QA vehicle {car_id}", "test-only", "a" * 64,
        )
        for i, car_id in enumerate(IDS)
    )


def source_run():
    samples = {
        car_id: tuple(
            LateralMotionSampleV377(t, 100.0 + i * 10 + t * 5, 180.0, 0.0)
            for t in (0.0, 1.0, 2.0)
        )
        for i, car_id in enumerate(IDS)
    }
    return LateralMotionRunV377(5000.0, samples)


class V453Tests(unittest.TestCase):
    def kwargs(self):
        return dict(
            roster_ids=IDS,
            wheel_geometry_records=records(),
            circuit_name="Monza",
            scenario_id="inside_pass",
            attacker_id="C00",
            defender_id="C01",
            max_lateral_speed_mps_by_car={car_id: 3.0 for car_id in IDS},
            max_lateral_accel_mps2_by_car={car_id: 5.0 for car_id in IDS},
            vehicle_length_m_by_car={car_id: 4.5 for car_id in IDS},
            vehicle_width_m_by_car={car_id: 2.0 for car_id in IDS},
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
        )

    def test_validated_manifest_dimensions_reach_v395_unchanged(self):
        expected_base = {car_id: item.wheelbase_m for car_id, item in zip(IDS, records())}
        expected_track = {car_id: item.wheel_track_m for car_id, item in zip(IDS, records())}
        with patch("V453.production_wheel_manifest_overtake_v453.run_track_aware_overtake_v395",
                   return_value="sentinel") as downstream:
            result = run_production_manifest_overtake_v453(source_run(), **self.kwargs())
        self.assertEqual(result, "sentinel")
        call = downstream.call_args.kwargs
        self.assertEqual(call["wheelbase_m_by_car"], expected_base)
        self.assertEqual(call["wheel_track_m_by_car"], expected_track)


    def test_default_uses_same_2024_gameplay_geometry_for_all_18_cars(self):
        payload = self.kwargs()
        payload.pop("wheel_geometry_records")
        with patch("V453.production_wheel_manifest_overtake_v453.run_track_aware_overtake_v395",
                   return_value="default-baseline") as downstream:
            result = run_production_manifest_overtake_v453(source_run(), **payload)
        self.assertEqual(result, "default-baseline")
        call = downstream.call_args.kwargs
        self.assertEqual(set(call["wheelbase_m_by_car"].values()), {3.6})
        self.assertEqual(set(call["wheel_track_m_by_car"].values()), {2.0})

    def test_rejects_manifest_roster_that_differs_from_simulation(self):
        payload = self.kwargs()
        payload["roster_ids"] = ("OTHER",) + IDS[1:]
        with self.assertRaisesRegex(ValueError, "match the simulation roster"):
            run_production_manifest_overtake_v453(source_run(), **payload)

    def test_rejects_incomplete_18_car_manifest(self):
        payload = self.kwargs()
        payload["wheel_geometry_records"] = records()[:-1]
        with self.assertRaisesRegex(ValueError, "exactly one"):
            run_production_manifest_overtake_v453(source_run(), **payload)

    def test_rejects_synthetic_or_malformed_runtime_record_type(self):
        payload = self.kwargs()
        payload["wheel_geometry_records"] = ("not-an-evidence-record",) + records()[1:]
        with self.assertRaisesRegex(ValueError, "unsupported record type"):
            run_production_manifest_overtake_v453(source_run(), **payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
