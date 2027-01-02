import unittest

from safety_car_restart_policy_v455 import (
    SafetyCarRestartActionV455 as Action,
    decide_safety_car_restart_v455,
)


class SafetyCarRestartPolicyV455Tests(unittest.TestCase):
    def test_sc_before_final_three_laps_keeps_normal_procedure(self):
        result = decide_safety_car_restart_v455(
            race_laps=60, current_lap=57, safety_car_deployed=True
        )
        self.assertEqual(result.action, Action.NORMAL_SAFETY_CAR)
        self.assertEqual(result.restart_laps, 0)

    def test_sc_on_lap_58_triggers_three_lap_red_flag_restart(self):
        result = decide_safety_car_restart_v455(
            race_laps=60, current_lap=58, safety_car_deployed=True
        )
        self.assertEqual(result.action, Action.RED_FLAG_THREE_LAP_RESTART)
        self.assertEqual(result.restart_laps, 3)

    def test_sc_on_lap_60_still_triggers_three_lap_restart(self):
        result = decide_safety_car_restart_v455(
            race_laps=60, current_lap=60, safety_car_deployed=True
        )
        self.assertEqual(result.restart_laps, 3)

    def test_prior_safety_cars_do_not_block_late_restart(self):
        result = decide_safety_car_restart_v455(
            race_laps=60, current_lap=59, safety_car_deployed=True
        )
        self.assertEqual(result.action, Action.RED_FLAG_THREE_LAP_RESTART)

    def test_second_sc_during_restart_does_not_extend_sprint(self):
        result = decide_safety_car_restart_v455(
            race_laps=60, current_lap=62,
            safety_car_deployed=True, sprint_active=True,
        )
        self.assertEqual(result.action, Action.FINISH_AT_SPRINT_END)
        self.assertEqual(result.restart_laps, 0)

    def test_no_sc_during_restart_continues_fixed_sprint(self):
        result = decide_safety_car_restart_v455(
            race_laps=60, current_lap=61,
            safety_car_deployed=False, sprint_active=True,
        )
        self.assertEqual(result.action, Action.CONTINUE_THREE_LAP_SPRINT)

    def test_lap_indices_must_be_integers_not_booleans_or_floats(self):
        for invalid in (True, False, 58.0, 58.5):
            with self.subTest(field="current_lap", value=invalid):
                with self.assertRaisesRegex(TypeError, "current_lap must be an integer"):
                    decide_safety_car_restart_v455(
                        race_laps=60, current_lap=invalid,
                        safety_car_deployed=True,
                    )
            with self.subTest(field="race_laps", value=invalid):
                with self.assertRaisesRegex(TypeError, "race_laps must be an integer"):
                    decide_safety_car_restart_v455(
                        race_laps=invalid, current_lap=58,
                        safety_car_deployed=True,
                    )


if __name__ == "__main__":
    unittest.main()
