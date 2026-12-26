import unittest
from dataclasses import replace

from f1_integrated_race_v93 import IntegratedRaceV93
from f1_integrated_race_engine_v91 import RaceResultV91, RaceStandingV91
from f1_tyre_strategy_v94 import DryStrategyValidationV94
from f1_start_procedure_v210 import (
    FALSE_START_PENALTY_S, CarStartAssessmentV210, FormationLapPlanV210,
    StartSignalV210, StartProcedureResultV210,
)
from f1_start_movement_order_v209 import StartMovementReportV209
from f1_start_penalty_classification_v211 import apply_start_penalties_and_classify_v211


CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


def make_race():
    rows = tuple(
        RaceStandingV91(
            lap=10, completed_laps=10, progress_laps=10.0, position=i,
            car_id=car_id, driver=f"Driver {i}", team=("Ferrari" if i <= 3 else "McLaren"),
            elapsed_s=1000.0 + (i - 1), gap_to_leader_s=float(i - 1),
            last_lap_s=100.0, rubber_remaining_percent=50.0, compound="Medium",
            fuel_remaining_kg=1.0, pit_stops=1, engine_health=99.0,
            last_driving_mode="NORMAL",
        )
        for i, car_id in enumerate(CAR_IDS, 1)
    )
    result = RaceResultV91(rows, rows, (), (), (), "V211 test race")
    return IntegratedRaceV93("Abu Dhabi", result, (), DryStrategyValidationV94(()))


def make_start(false_start_ids=()):
    assessments = tuple(
        CarStartAssessmentV210(
            car_id=car_id, reaction_time_s=None if car_id in false_start_ids else 0.28,
            reaction_category="FALSE_START" if car_id in false_start_ids else "EXCELLENT",
            false_start=True if car_id in false_start_ids else False,
            penalty_seconds=FALSE_START_PENALTY_S if car_id in false_start_ids else 0.0,
        )
        for car_id in CAR_IDS
    )
    return StartProcedureResultV210(
        formation_lap=FormationLapPlanV210(1, CAR_IDS, CAR_IDS[0], "NO_OVERTAKING", True),
        signal=StartSignalV210(0.0, 5.0, (5.0, 6.0, 7.0, 8.0, 9.0), 10.0, 1.0, 123),
        movement_report=StartMovementReportV209(None, (), "RECORDED", False, ()),
        car_assessments=assessments,
        total_false_start_penalty_seconds=5.0 * len(false_start_ids),
    )


class V211StartPenaltyClassificationTests(unittest.TestCase):
    def test_false_start_penalty_changes_official_final_order_before_v95(self):
        race = make_race()
        out = apply_start_penalties_and_classify_v211(race, make_start((CAR_IDS[0],)))
        self.assertEqual(out.pre_penalty_order[0], CAR_IDS[0])
        self.assertEqual(out.final_order[0], CAR_IDS[1])
        self.assertEqual(out.final_order[1], CAR_IDS[2])
        self.assertEqual(out.final_order[2], CAR_IDS[3])
        self.assertEqual(out.final_order[3], CAR_IDS[4])
        self.assertEqual(out.final_order[4], CAR_IDS[0])
        self.assertEqual(out.final_order[5], CAR_IDS[5])
        self.assertEqual(out.applied_penalties[0].seconds, 5.0)
        self.assertEqual(out.classified_race.classification[2].points, 4.0)
        self.assertEqual(out.classification_status, "V210_FALSE_START_PENALTIES_APPLIED_BEFORE_V95")

    def test_no_false_start_preserves_final_order_and_points(self):
        race = make_race()
        out = apply_start_penalties_and_classify_v211(race, make_start())
        self.assertEqual(out.pre_penalty_order, out.final_order)
        self.assertEqual(out.applied_penalties, ())
        self.assertEqual(out.classified_race.classification[0].points, 10.0)

    def test_original_race_is_immutable_and_lap_trace_is_unchanged(self):
        race = make_race()
        before = race.result.final_standings
        out = apply_start_penalties_and_classify_v211(race, make_start((CAR_IDS[0],)))
        self.assertEqual(race.result.final_standings, before)
        self.assertEqual(out.classified_race.race.result.lap_standings, race.result.lap_standings)

    def test_rejects_missing_or_duplicate_start_assessments(self):
        race, start = make_race(), make_start()
        with self.assertRaisesRegex(ValueError, "exact 18"):
            apply_start_penalties_and_classify_v211(race, replace(start, car_assessments=start.car_assessments[:-1]))
        duplicate = start.car_assessments[:-1] + (start.car_assessments[0],)
        with self.assertRaisesRegex(ValueError, "exact 18"):
            apply_start_penalties_and_classify_v211(race, replace(start, car_assessments=duplicate))

    def test_rejects_wrong_false_start_penalty_and_non_false_start_penalty(self):
        race, start = make_race(), make_start((CAR_IDS[0],))
        wrong = replace(start.car_assessments[0], penalty_seconds=10.0)
        with self.assertRaisesRegex(ValueError, "approved 5 seconds"):
            apply_start_penalties_and_classify_v211(race, replace(start, car_assessments=(wrong,) + start.car_assessments[1:]))
        unjustified = replace(start.car_assessments[1], penalty_seconds=5.0)
        with self.assertRaisesRegex(ValueError, "only applies"):
            apply_start_penalties_and_classify_v211(race, replace(start, car_assessments=(start.car_assessments[0], unjustified) + start.car_assessments[2:]))

    def test_recalculates_gap_and_preserves_shared_points_logic(self):
        race = make_race()
        rows = list(race.result.final_standings)
        # A false start on car 1 adds 5 seconds, putting it behind cars 2–6.
        out = apply_start_penalties_and_classify_v211(race, make_start((CAR_IDS[0],)))
        final = out.classified_race.race.result.final_standings
        self.assertEqual(final[0].gap_to_leader_s, 0.0)
        self.assertEqual(final[2].gap_to_leader_s, 2.0)
        self.assertEqual(sum(x.points for x in out.classified_race.classification), 26.0)


if __name__ == "__main__":
    unittest.main()
