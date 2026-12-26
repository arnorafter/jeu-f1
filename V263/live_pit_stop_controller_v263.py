"""V263 — manual STOP/RELEASE controls bound to real V101 pit events.

The controller pauses the race worker only when the player's car reaches an
actual pit-box event. The engine's measured pit-lane and tyre-service losses
remain the only time added to the race clock; button waits add no invented time.
"""
from __future__ import annotations

from dataclasses import replace
from threading import Event, RLock
from typing import Any, Mapping

from V258.live_grand_prix_interaction_v258 import (
    PitInteractionV258, RaceInteractionError, pit_interaction_v258,
)


class LivePitStopControllerV263:
    """Coordinate the real pit event with the player's STOP and RELEASE presses."""

    def __init__(self, car_id: str) -> None:
        if not isinstance(car_id, str) or not car_id.strip():
            raise ValueError("A player car ID is required")
        self._state = PitInteractionV258(car_id)
        self._lock = RLock()
        self._action_ready = Event()
        self._waiting_for: str | None = None
        self._event: dict[str, Any] = {}

    def _public_state(self) -> dict[str, Any]:
        state = self._state
        return {
            "car_id": state.car_id,
            "phase": state.phase,
            "box_target_visible": state.box_target_visible,
            "pitman_release_signalled": state.pitman_release_signalled,
            "stop_button_presses": state.stop_button_presses,
            "release_button_presses": state.release_button_presses,
            "waiting_for": self._waiting_for,
            "lap": self._event.get("lap"),
            "compound_before": self._event.get("compound_before"),
            "compound_fitted": self._event.get("compound_fitted"),
            "pit_lane_loss_s": self._event.get("pit_lane_loss_s"),
            "tyre_change_s": self._event.get("tyre_change_s"),
            "total_loss_s": self._event.get("total_loss_s"),
        }

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return self._public_state()

    def arrive_at_box(self, event: Mapping[str, Any]) -> None:
        with self._lock:
            if self._state.phase == "RELEASED":
                self._state = PitInteractionV258(self._state.car_id)
            if self._state.phase == "TRACK":
                self._state = pit_interaction_v258(self._state, "CALL_PIT")
            self._state = pit_interaction_v258(self._state, "BOX_TARGET_VISIBLE")
            self._event = dict(event)
            self._waiting_for = "STOP"
            self._action_ready.clear()
        self._action_ready.wait()

    def service_completed(self, event: Mapping[str, Any]) -> None:
        with self._lock:
            self._event = dict(event)
            # V258's SERVICE_COMPLETED transition resets optional counters and
            # history to their dataclass defaults; retain this live stop's audit
            # trail while still using its validated phase transition.
            prior_stop_presses = self._state.stop_button_presses
            prior_release_presses = self._state.release_button_presses
            prior_history = self._state.history
            self._state = pit_interaction_v258(self._state, "SERVICE_COMPLETED")
            self._state = replace(
                self._state,
                stop_button_presses=prior_stop_presses,
                release_button_presses=prior_release_presses,
                history=prior_history + ("SERVICE_COMPLETED",),
            )
            self._state = pit_interaction_v258(self._state, "PITMAN_RELEASE_SIGNAL")
            self._waiting_for = "RELEASE"
            self._action_ready.clear()
        self._action_ready.wait()
        with self._lock:
            self._waiting_for = None

    def act(self, action: str) -> dict[str, Any]:
        with self._lock:
            if action == "STOP":
                self._state = pit_interaction_v258(self._state, "PRESS_STOP_BUTTON")
                self._waiting_for = None
                self._action_ready.set()
            elif action == "RELEASE":
                self._state = pit_interaction_v258(self._state, "PRESS_RELEASE_BUTTON")
                self._waiting_for = None
                self._action_ready.set()
            else:
                raise RaceInteractionError("Choose STOP or RELEASE")
            return self._public_state()

    def engine_callback(self, phase: str, event: Mapping[str, Any]) -> None:
        if event.get("car_id") != self._state.car_id:
            return
        if phase == "BOX_ARRIVAL":
            self.arrive_at_box(event)
        elif phase == "SERVICE_COMPLETED":
            self.service_completed(event)
        else:
            raise RaceInteractionError("Unknown live pit event phase")


__all__ = ["LivePitStopControllerV263"]
