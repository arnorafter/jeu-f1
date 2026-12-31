"""V386 integration contract tests."""
from dataclasses import dataclass

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
import unittest

from V386.integrated_overtake_engine_v386 import (
    _adjust_standings_for_graining, load_validated_engines_v386,
    run_integrated_overtake_v386,
)


class V386LegacyArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engines = load_validated_engines_v386()

    def test_all_approved_engines_load_from_original_archive(self):
        self.assertEqual(set(self.engines), {"V51", "V52", "V54", "V55", "V44"})

    def test_existing_entry_points_are_present(self):
        self.assertTrue(callable(self.engines["V51"].decide_driver_action_v51))
        self.assertTrue(callable(self.engines["V54"].resolve_duel_v54))
        self.assertTrue(callable(self.engines["V55"].simulate_race_with_duels_v55))
        self.assertTrue(callable(self.engines["V44"].advance_tyre_set))
        tyre = self.engines["V44"].TyreSet("T-test", "Soft")
        lap = self.engines["V44"].TyreLapInput(slip_angle=0.25, attack=0.8, traffic=0.4)
        tyre_result = self.engines["V44"].advance_tyre_set(tyre, lap=lap, seed=7)
        self.assertGreaterEqual(tyre_result.graining_loss_s, 0.0)

    def test_v55_is_the_existing_v52_v54_race_adapter(self):
        self.assertTrue(hasattr(self.engines["V55"], "DuelOpportunityV55"))
        self.assertTrue(hasattr(self.engines["V54"], "DuelTuningV54"))
        self.assertTrue(hasattr(self.engines["V52"], "RaceCarAIConfigV52"))

    def test_graining_is_added_without_readding_other_tyre_losses(self):
        @dataclass(frozen=True)
        class Standing:
            car_id: str
            elapsed_s: float
            last_lap_s: float
            position: int
            gap_to_leader_s: float
            lap: int = 1

        rows = (
            Standing("A", 100.0, 80.0, 1, 0.0),
            Standing("B", 100.2, 80.1, 2, 0.2),
        )
        result = _adjust_standings_for_graining(rows, {"A": 0.4, "B": 0.0}, event_lap=1)
        self.assertEqual([r.car_id for r in result], ["B", "A"])
        self.assertAlmostEqual(result[0].elapsed_s, 100.2)
        self.assertAlmostEqual(result[1].elapsed_s, 100.4)
        self.assertEqual([r.position for r in result], [1, 2])
        self.assertAlmostEqual(result[1].gap_to_leader_s, 0.2)

    def test_graining_persists_in_cumulative_times_after_event_lap(self):
        @dataclass(frozen=True)
        class Standing:
            car_id: str
            elapsed_s: float
            last_lap_s: float
            position: int
            gap_to_leader_s: float
            lap: int

        rows = (
            Standing("A", 100.0, 100.0, 1, 0.0, 1),
            Standing("B", 100.2, 100.2, 2, 0.2, 1),
            Standing("A", 200.0, 100.0, 1, 0.0, 2),
            Standing("B", 200.2, 100.0, 2, 0.2, 2),
            Standing("A", 300.0, 100.0, 1, 0.0, 3),
            Standing("B", 300.2, 100.0, 2, 0.2, 3),
        )
        result = _adjust_standings_for_graining(
            rows, {"A": 0.4, "B": 0.0}, event_lap=1, from_event_lap=True
        )
        by_key = {(r.car_id, r.lap): r for r in result}
        self.assertAlmostEqual(by_key[("A", 1)].elapsed_s, 100.4)
        self.assertAlmostEqual(by_key[("A", 2)].elapsed_s, 200.4)
        self.assertAlmostEqual(by_key[("A", 3)].elapsed_s, 300.4)
        self.assertAlmostEqual(by_key[("A", 1)].last_lap_s, 100.4)
        self.assertAlmostEqual(by_key[("A", 2)].last_lap_s, 100.0)
        self.assertAlmostEqual(by_key[("A", 3)].last_lap_s, 100.0)
        self.assertAlmostEqual(by_key[("B", 3)].elapsed_s, 300.2)

    def test_full_physical_duel_v52_v54_and_v44_composition(self):
        v51, v52 = self.engines["V51"], self.engines["V52"]
        teams = ("Ferrari", "McLaren", "Mercedes", "Benetton", "Williams", "Red Bull")
        profiles = [
            v51.DriverProfileV51(
                driver=f"Driver {i}", team=teams[i // 3],
                setup=75, overtaking=75, defense=75, qualifying=75,
                risk=75, tyre_management=75, fast_corner=75, slow_corner=75,
                tactics=75, pressure=75, dry=75, wet=75,
            )
            for i in range(18)
        ]
        cars = []
        for i in (1, 0, *range(2, 18)):
            profile = profiles[i]
            base = 90.0 if i == 1 else 90.5 if i == 0 else 91.0 + i
            cars.append(v52.RaceCarAIV52(
                car_id=f"C{i:02d}", profile=profile,
                base_lap_time_s=base, crew_skill=75,
            ))

        times = (0.0, 2.0, 4.0, 6.0, 8.0)
        attacker = (92.0, 106.0, 120.0, 136.0, 150.0)
        defender = (100.0, 110.0, 120.0, 130.0, 140.0)
        samples = {}
        for i in range(18):
            cid = f"C{i:02d}"
            distances = attacker if i == 0 else defender if i == 1 else tuple(
                300.0 + i * 50.0 + t * 5.0 for t in times
            )
            samples[cid] = tuple(
                LateralMotionSampleV377(t, d, 180.0, 0.0)
                for t, d in zip(times, distances)
            )
        source_run = LateralMotionRunV377(5000.0, samples)

        tyre = self.engines["V44"]
        tyre_inputs = {}
        for i in range(18):
            cid = f"C{i:02d}"
            is_duel_pair = cid in ("C00", "C01")
            tyre_inputs[cid] = {
                "tyre_set": tyre.TyreSet(f"T-{cid}", "Soft"),
                "lap_input": tyre.TyreLapInput(
                    track_temp_c=40.0,
                    tyre_temp_c=115.0 if is_duel_pair else 95.0,
                    slip_angle=0.5 if is_duel_pair else 0.0,
                    lockup=0.4 if is_duel_pair else 0.0,
                    attack=0.9 if is_duel_pair else 0.0,
                    traffic=0.8 if is_duel_pair else 0.0,
                ),
                "seed": 77 + i,
                "lap": 1,
            }
        result = run_integrated_overtake_v386(
            source_run,
            scenario_id="inside_pass",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={f"C{i:02d}": 3.0 for i in range(18)},
            max_lateral_accel_mps2_by_car={f"C{i:02d}": 5.0 for i in range(18)},
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
            cars=cars,
            race_config=v52.RaceCarAIConfigV52(race_laps=5, pit_lane_loss_s=20.0),
            opportunity={
                "lap": 1, "window_id": "V386-test",
                "opportunity_strength": 1.0, "max_gap_s": 2.0,
                "relative_gap_gain_s": 0.2,
            },
            tyre_inputs_by_car=tyre_inputs,
        )
        self.assertTrue(result.physical_run.accepted)
        self.assertTrue(result.duel_opportunity_enabled)
        self.assertEqual(len(result.race_result.final_standings), 18)
        self.assertEqual(len(result.graining_adjusted_standings), 18)
        self.assertEqual(result.race_result.final_standings, result.graining_adjusted_standings)
        self.assertEqual(len(result.race_result.duels), 1)
        self.assertEqual(set(result.graining_loss_s_by_car), {f"C{i:02d}" for i in range(18)})
        self.assertGreater(sum(result.graining_loss_s_by_car.values()), 0.0)


if __name__ == "__main__":
    unittest.main()
