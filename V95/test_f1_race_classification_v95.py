import unittest
from dataclasses import replace

from f1_integrated_race_v93 import IntegratedRaceV93
from f1_integrated_race_engine_v91 import RaceResultV91, RaceStandingV91
from f1_race_physics_v40 import CircuitProfile
from f1_tyre_strategy_v94 import DryStrategyValidationV94
from f1_race_classification_v95 import classify_race_v95, POINTS_BY_POSITION_V95


def standing(position, car, elapsed, team="Ferrari"):
    return RaceStandingV91(
        lap=10, completed_laps=10, progress_laps=10.0, position=position,
        car_id=f"CAR-{car:02d}", driver=f"Driver {car}", team=team,
        elapsed_s=elapsed, gap_to_leader_s=elapsed-1000.0, last_lap_s=100.0,
        rubber_remaining_percent=50.0, compound="Medium", fuel_remaining_kg=1.0,
        pit_stops=1, engine_health=99.0, last_driving_mode="NORMAL",
    )


def race_with(rows):
    result = RaceResultV91(
        final_standings=tuple(rows), lap_standings=tuple(rows), decisions=(),
        physics_ledger=(), pit_events=(), note="test fixture",
    )
    return IntegratedRaceV93("Abu Dhabi", result, (), DryStrategyValidationV94(()))


class V95ClassificationTests(unittest.TestCase):
    def test_untied_scale_is_exactly_frozen(self):
        rows = [standing(i, i, 1000.0+i, "Ferrari" if i <= 2 else "McLaren")
                for i in range(1, 19)]
        out = classify_race_v95(race_with(rows))
        self.assertEqual(tuple(x.points for x in out.classification[:6]),
                         tuple(float(x) for x in POINTS_BY_POSITION_V95))
        self.assertTrue(all(x.points == 0 for x in out.classification[6:]))

    def test_exact_tie_shares_points_of_all_occupied_places(self):
        rows = [standing(1, 1, 1000.0), standing(2, 2, 1000.0)]
        rows += [standing(i, i, 1000.0+i) for i in range(3, 19)]
        out = classify_race_v95(race_with(rows))
        self.assertEqual(out.classification[0].points, 8.0)
        self.assertEqual(out.classification[1].points, 8.0)
        self.assertEqual(out.classification[0].tied_positions, (1, 2))

    def test_tie_across_sixth_and_seventh_shares_one_point(self):
        rows = [standing(i, i, 1000.0+i) for i in range(1, 6)]
        rows += [standing(6, 6, 1006.0), standing(7, 7, 1006.0)]
        rows += [standing(i, i, 1000.0+i) for i in range(8, 19)]
        out = classify_race_v95(race_with(rows))
        self.assertEqual(out.classification[5].points, 0.5)
        self.assertEqual(out.classification[6].points, 0.5)

    def test_one_thousandth_difference_is_not_a_tie(self):
        rows = [standing(1, 1, 1000.000), standing(2, 2, 1000.001)]
        rows += [standing(i, i, 1000.0+i) for i in range(3, 19)]
        out = classify_race_v95(race_with(rows))
        self.assertEqual(out.classification[0].points, 10.0)
        self.assertEqual(out.classification[1].points, 6.0)

    def test_team_totals_are_aggregated(self):
        rows = [standing(1, 1, 1000.0, "Ferrari"),
                standing(2, 2, 1001.0, "Ferrari")]
        rows += [standing(i, i, 1000.0+i, "McLaren") for i in range(3, 19)]
        out = classify_race_v95(race_with(rows))
        totals = dict(out.points_by_team)
        self.assertEqual(totals["Ferrari"], 16.0)
        self.assertEqual(totals["McLaren"], 10.0)

    def test_rejects_incomplete_or_duplicate_classification(self):
        rows = [standing(i, i, 1000.0+i) for i in range(1, 18)]
        with self.assertRaisesRegex(ValueError, "exactly 18"):
            classify_race_v95(race_with(rows))
        rows.append(standing(17, 18, 1020.0))
        with self.assertRaisesRegex(ValueError, "unique car IDs"):
            classify_race_v95(race_with(rows))


if __name__ == "__main__":
    unittest.main()
