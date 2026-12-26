import unittest

from f1_formation_lap_kinematics_v212 import simulate_formation_lap_v212


IDS = tuple(f"CAR{i:02d}" for i in range(1, 19))


def fixture(**overrides):
    args = dict(
        car_order=IDS,
        track_length_m=1000.0,
        grid_gaps_m=[10.0] * 17,
        speed_samples_mps={car: [100.0] for car in IDS},
        time_step_s=0.1,
        max_duration_s=100.0,
    )
    args.update(overrides)
    return args


class FormationLapV212Tests(unittest.TestCase):
    def test_all_18_complete_in_original_grid_order(self):
        result = simulate_formation_lap_v212(**fixture())
        self.assertEqual(len(result.cars), 18)
        self.assertEqual(result.car_order, IDS)
        self.assertTrue(result.physical_lap_simulated)
        self.assertFalse(result.overtaking_occurred)
        self.assertEqual([x.grid_position for x in result.cars], list(range(1, 19)))
        self.assertEqual([x.finish_progress_m for x in result.cars], [1000.0 - 10.0 * i for i in range(18)])
        self.assertTrue(all(result.cars[i].finish_time_s <= result.cars[i+1].finish_time_s
                            for i in range(17)))

    def test_faster_following_car_cannot_overtake(self):
        speeds = {car: [60.0] for car in IDS}
        speeds[IDS[-1]] = [180.0]
        result = simulate_formation_lap_v212(**fixture(speed_samples_mps=speeds))
        self.assertEqual(result.car_order, IDS)
        self.assertGreaterEqual(result.cars[-1].finish_time_s, result.cars[-2].finish_time_s)

    def test_variable_speed_samples_are_used(self):
        speeds = {car: [50.0, 100.0, 120.0] for car in IDS}
        result = simulate_formation_lap_v212(**fixture(speed_samples_mps=speeds))
        self.assertGreater(result.simulated_duration_s, 8.0)

    def test_rejects_wrong_grid_size(self):
        with self.assertRaises(ValueError):
            simulate_formation_lap_v212(**fixture(car_order=IDS[:-1]))

    def test_rejects_duplicate_ids(self):
        bad = list(IDS)
        bad[-1] = bad[0]
        with self.assertRaises(ValueError):
            simulate_formation_lap_v212(**fixture(car_order=bad))

    def test_rejects_missing_speed_data(self):
        speeds = {car: [100.0] for car in IDS[:-1]}
        with self.assertRaises(ValueError):
            simulate_formation_lap_v212(**fixture(speed_samples_mps=speeds))

    def test_rejects_unvalidated_gap_count_and_values(self):
        with self.assertRaises(ValueError):
            simulate_formation_lap_v212(**fixture(grid_gaps_m=[10.0] * 16))
        with self.assertRaises(ValueError):
            simulate_formation_lap_v212(**fixture(grid_gaps_m=[0.0] * 17))

    def test_rejects_grid_gaps_that_consume_the_whole_circuit(self):
        with self.assertRaisesRegex(ValueError, "total grid gaps"):
            simulate_formation_lap_v212(**fixture(track_length_m=219.0, grid_gaps_m=[60.0] + [10.0] * 16))
        with self.assertRaisesRegex(ValueError, "total grid gaps"):
            simulate_formation_lap_v212(**fixture(track_length_m=170.0, grid_gaps_m=[10.0] * 17))

    def test_rejects_non_finite_or_boolean_speed(self):
        speeds = {car: [100.0] for car in IDS}
        speeds[IDS[0]] = [True]
        with self.assertRaises(ValueError):
            simulate_formation_lap_v212(**fixture(speed_samples_mps=speeds))

    def test_duration_guard_is_enforced(self):
        with self.assertRaises(TimeoutError):
            simulate_formation_lap_v212(**fixture(max_duration_s=1.0))


if __name__ == "__main__":
    unittest.main()
