import unittest

from V258.live_grand_prix_interaction_v258 import (
    RaceInteractionError, RaceSignalV258, PitInteractionV258,
    answer_engineer_question_v258, camera_cue_v258,
    pit_interaction_v258, select_next_flash_v258,
)


class LiveGrandPrixInteractionV258Tests(unittest.TestCase):
    def test_quiet_lap_has_no_forced_flash(self):
        self.assertIsNone(select_next_flash_v258([], current_lap=8))

    def test_only_one_flash_is_presented_and_highest_priority_wins(self):
        signals = [
            RaceSignalV258("weather-8", 8, "WEATHER_CHANGE", "La pluie arrive", 70),
            RaceSignalV258("pass-8", 8, "OVERTAKE_OPPORTUNITY", "Fenêtre de dépassement", 90, True),
            RaceSignalV258("sc-8", 8, "SAFETY_CAR", "Safety Car", 100, True),
        ]
        flash = select_next_flash_v258(signals, 8)
        self.assertEqual(flash.event_id, "sc-8")
        self.assertTrue(flash.requires_decision)

    def test_already_shown_flash_is_not_repeated(self):
        signal = RaceSignalV258("pass-8", 8, "OVERTAKE_OPPORTUNITY", "Dépassement possible")
        self.assertIsNone(select_next_flash_v258([signal], 8, ["pass-8"]))

    def test_future_or_unknown_flash_is_rejected(self):
        with self.assertRaises(RaceInteractionError):
            select_next_flash_v258(
                [RaceSignalV258("future", 9, "SAFETY_CAR", "Safety Car")], 8
            )
        with self.assertRaises(RaceInteractionError):
            select_next_flash_v258(
                [RaceSignalV258("unknown", 8, "RANDOM", "Événement")], 8
            )

    def test_confirmed_overtake_and_defence_signals_are_valid_flash_kinds(self):
        for kind in ("OVERTAKE_CONFIRMED", "DEFENCE_CONFIRMED",
                     "OVERTAKE_ATTEMPT", "DEFENCE_ATTEMPT"):
            flash = select_next_flash_v258(
                [RaceSignalV258("event-" + kind, 3, kind, "Action confirmée")], 3
            )
            self.assertEqual(flash.kind, kind)

    def test_engineer_returns_only_observed_rival_facts(self):
        state = {
            "rivals": [{"driver": "Rival", "position": 4}],
            "gaps": {"Rival": 0.8},
            "future_weather": "sunny",
            "hidden_optima": {"front_wing": 73},
        }
        answer = answer_engineer_question_v258("RIVALS", state)
        self.assertEqual(set(answer["facts"]), {"rivals", "gaps"})
        self.assertFalse(answer["forecast_invented"])
        self.assertFalse(answer["hidden_optima_accessed"])

    def test_engineer_says_when_no_reliable_data_exists(self):
        answer = answer_engineer_question_v258("WEATHER", {})
        self.assertFalse(answer["available"])
        self.assertIn("pas encore", answer["message"])

    def test_engineer_does_not_invent_tyre_temperature(self):
        answer = answer_engineer_question_v258(
            "TYRES", {"wear_percent": {"me": 55}, "weather_now": "dry"}
        )
        self.assertEqual(answer["facts"], {"wear_percent": {"me": 55}})
        self.assertNotIn("tyre_temperatures_c", answer["facts"])

    def test_pit_stop_requires_call_and_box_marker(self):
        state = PitInteractionV258("player-car")
        with self.assertRaises(RaceInteractionError):
            pit_interaction_v258(state, "PRESS_STOP_BUTTON")
        state = pit_interaction_v258(state, "CALL_PIT")
        with self.assertRaises(RaceInteractionError):
            pit_interaction_v258(state, "PRESS_STOP_BUTTON")
        state = pit_interaction_v258(state, "BOX_TARGET_VISIBLE")
        self.assertEqual(state.phase, "STOP_WINDOW_OPEN")

    def test_stop_button_stops_exactly_once_at_visible_marker(self):
        state = PitInteractionV258("player-car")
        for action in ("CALL_PIT", "BOX_TARGET_VISIBLE", "PRESS_STOP_BUTTON"):
            state = pit_interaction_v258(state, action)
        self.assertEqual(state.phase, "STOPPED")
        self.assertEqual(state.stop_button_presses, 1)
        with self.assertRaises(RaceInteractionError):
            pit_interaction_v258(state, "PRESS_STOP_BUTTON")

    def test_release_button_waits_for_service_and_pitman_signal(self):
        state = PitInteractionV258("player-car")
        for action in ("CALL_PIT", "BOX_TARGET_VISIBLE", "PRESS_STOP_BUTTON"):
            state = pit_interaction_v258(state, action)
        with self.assertRaises(RaceInteractionError):
            pit_interaction_v258(state, "PRESS_RELEASE_BUTTON")
        state = pit_interaction_v258(state, "SERVICE_COMPLETED")
        with self.assertRaises(RaceInteractionError):
            pit_interaction_v258(state, "PRESS_RELEASE_BUTTON")
        state = pit_interaction_v258(state, "PITMAN_RELEASE_SIGNAL")
        self.assertTrue(state.pitman_release_signalled)
        state = pit_interaction_v258(state, "PRESS_RELEASE_BUTTON")
        self.assertEqual(state.phase, "RELEASED")
        self.assertEqual(state.release_button_presses, 1)

    def test_camera_cuts_to_duel_for_overtake_and_defence(self):
        attack = camera_cue_v258(
            "OVERTAKE_ATTEMPT", driver="Player", rival="Rival", preferred_view="IMMERSIVE"
        )
        defence = camera_cue_v258(
            "DEFENCE_ATTEMPT", driver="Player", rival="Rival", preferred_view="BROADCAST"
        )
        self.assertEqual(attack["shot"], "DUEL_ONBOARD")
        self.assertEqual(defence["shot"], "TRACKSIDE_DUEL")
        self.assertTrue(attack["camera_cut_requested"])
        self.assertFalse(attack["event_invented"])

    def test_pit_entry_and_release_get_dedicated_camera_shots(self):
        entry = camera_cue_v258("PIT_ENTRY", driver="Player")
        release = camera_cue_v258(
            "PIT_RELEASE", driver="Player", preferred_view="BROADCAST"
        )
        self.assertEqual(entry["shot"], "PIT_LANE_ONBOARD")
        self.assertEqual(release["shot"], "PIT_LANE_BROADCAST")

    def test_camera_needs_real_battle_pair(self):
        with self.assertRaises(RaceInteractionError):
            camera_cue_v258("OVERTAKE_ATTEMPT", driver="Player")
        with self.assertRaises(RaceInteractionError):
            camera_cue_v258("UNKNOWN_EVENT", driver="Player")


if __name__ == "__main__":
    unittest.main(verbosity=2)
