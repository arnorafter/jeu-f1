"""V386 integration contract tests."""
from dataclasses import dataclass
import unittest
import inspect

from V386.integrated_overtake_engine_v386 import (
    _adjust_standings_for_graining, load_validated_engines_v386,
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
        print("V44 advance:", inspect.signature(self.engines["V44"].advance_tyre_set))
        print("V44 config:", inspect.signature(self.engines["V44"].TyreModelConfig))
        print("V44 input:", inspect.signature(self.engines["V44"].TyreLapInput))
        print("V44 set:", inspect.signature(self.engines["V44"].TyreSet))
        print("V55 opportunity:", inspect.signature(self.engines["V55"].DuelOpportunityV55))
        print("V55 run:", inspect.signature(self.engines["V55"].simulate_race_with_duels_v55))
        print("V52 config:", inspect.signature(self.engines["V52"].RaceCarAIConfigV52))
        print("V52 car:", inspect.signature(self.engines["V52"].RaceCarAIV52))
        print("V55 result:", inspect.signature(self.engines["V55"].RaceResultV55))
        print("V52 standing:", inspect.signature(self.engines["V52"].RaceStandingV52))
        print("V51 profile:", inspect.signature(self.engines["V51"].DriverProfileV51))
        print("V51 situation:", inspect.signature(self.engines["V51"].RaceSituationV51))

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


if __name__ == "__main__":
    unittest.main()
