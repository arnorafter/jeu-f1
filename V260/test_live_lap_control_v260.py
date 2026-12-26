import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101


ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def build_race():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        roster = list(csv.DictReader(source))
    cars = tuple(
        RaceCarV91(
            f"CAR-{index:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (index % 6) * 0.04, 110.0, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        )
        for index, row in enumerate(roster, 1)
    )
    config = RaceConfigV91(
        race_laps=4,
        circuit=CircuitProfile("V260 live control test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        require_two_slick_compounds=False,
        seed=20261226,
    )
    return cars, config


class LiveLapControlV260Tests(unittest.TestCase):
    def test_player_pit_choice_is_applied_after_selected_lap(self):
        cars, config = build_race()
        calls = []

        def control(lap, previous_standings, previous_ledger, previous_pits):
            calls.append((lap, len(previous_standings), len(previous_ledger)))
            if lap == 2:
                return {"pit_compounds": {"CAR-01": "Hard"}}
            return {}

        result = simulate_event_driven_race_v101(
            cars, config, lap_control_source=control
        )
        self.assertEqual([x[0] for x in calls], [1, 2, 3, 4])
        self.assertEqual(calls[0][1:], (0, 0))
        self.assertEqual(calls[1][1:], (18, 18))
        player_stops = [event for event in result.pit_events if event.car_id == "CAR-01"]
        self.assertEqual(len(player_stops), 1)
        self.assertEqual(player_stops[0].lap, 2)
        self.assertEqual(player_stops[0].compound_fitted, "Hard")

    def test_player_engine_mode_override_is_accepted_for_current_lap(self):
        cars, config = build_race()
        observed_calls = []

        def control(lap, previous_standings, previous_ledger, previous_pits):
            observed_calls.append((lap, tuple(row.lap for row in previous_standings)))
            if lap == 1:
                return {"engine_modes": {"CAR-01": "Performance"}}
            return {}

        result = simulate_event_driven_race_v101(
            cars, config, lap_control_source=control
        )
        baseline = simulate_event_driven_race_v101(cars, config)
        self.assertEqual(observed_calls[0], (1, ()))
        self.assertEqual(len(result.final_standings), 18)
        controlled_fuel = next(
            row.fuel_after_kg for row in result.physics_ledger
            if row.car_id == "CAR-01" and row.lap == 1
        )
        baseline_fuel = next(
            row.fuel_after_kg for row in baseline.physics_ledger
            if row.car_id == "CAR-01" and row.lap == 1
        )
        self.assertLess(controlled_fuel, baseline_fuel)

    def test_callback_cannot_receive_future_lap_observations(self):
        cars, config = build_race()
        seen = []

        def control(lap, previous_standings, previous_ledger, previous_pits):
            self.assertTrue(all(row.lap < lap for row in previous_standings))
            self.assertTrue(all(row.lap < lap for row in previous_ledger))
            seen.append(lap)
            return {}

        simulate_event_driven_race_v101(cars, config, lap_control_source=control)
        self.assertEqual(seen, [1, 2, 3, 4])

    def test_unknown_car_or_invalid_engine_mode_is_rejected(self):
        cars, config = build_race()
        with self.assertRaises(ValueError):
            simulate_event_driven_race_v101(
                cars, config,
                lap_control_source=lambda *args: {"pit_compounds": {"UNKNOWN": "Hard"}},
            )
        with self.assertRaises(ValueError):
            simulate_event_driven_race_v101(
                cars, config,
                lap_control_source=lambda *args: {"engine_modes": {"CAR-01": "SUPER"}},
            )

    def test_unknown_directive_is_rejected_and_player_can_change_planned_pit_compound(self):
        cars, config = build_race()
        with self.assertRaises(ValueError):
            simulate_event_driven_race_v101(
                cars, config,
                lap_control_source=lambda *args: {"future_weather": "sunny"},
            )
        cars, config = build_race()
        config = RaceConfigV91(
            race_laps=config.race_laps, circuit=config.circuit, weather=config.weather,
            pit_lane_loss_s=config.pit_lane_loss_s,
            pit_plans=(PitPlanV91(2, "CAR-01", "Soft"),),
            require_two_slick_compounds=False, seed=config.seed,
        )
        result = simulate_event_driven_race_v101(
            cars, config,
            lap_control_source=lambda lap, *args: (
                {"pit_compounds": {"CAR-01": "Hard"}} if lap == 2 else {}
            ),
        )
        player_stops = [event for event in result.pit_events if event.car_id == "CAR-01"]
        self.assertEqual(len(player_stops), 1)
        self.assertEqual(player_stops[0].lap, 2)
        self.assertEqual(player_stops[0].compound_fitted, "Hard")


if __name__ == "__main__":
    unittest.main(verbosity=2)
