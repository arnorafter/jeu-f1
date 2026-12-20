"""V125 — convert historical SC windows into explicit, reviewable V98 plans.

The historical source provides deployment and call-in laps only. The queue
lap and lapped-car release decision remain explicit caller inputs; this module
never guesses either sporting decision.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_schedule_v99 import SafetyCarIntervalV99


@dataclass(frozen=True)
class SafetyCarCandidateV125:
    gp: str
    source_session_key: str
    incident_id: str
    deploy_lap: int
    call_in_lap: int
    restart_lap: int
    race_laps: int

    def to_v99_interval(self) -> SafetyCarIntervalV99:
        """Return the inclusive physical neutralisation laps for V91."""
        return SafetyCarIntervalV99(
            self.deploy_lap, self.call_in_lap, self.incident_id
        )

    def to_v98_plan(
        self, *, queue_lap: int, release_lapped_cars: bool
    ) -> SafetyCarPlanV98:
        """Build a V98 plan only when both unresolved game decisions are supplied."""
        if type(queue_lap) is not int:
            raise ValueError("V125 queue_lap must be an explicit integer")
        if type(release_lapped_cars) is not bool:
            raise ValueError("V125 release_lapped_cars must be an explicit boolean")
        plan = SafetyCarPlanV98(
            deploy_lap=self.deploy_lap,
            queue_lap=queue_lap,
            release_lapped_cars=release_lapped_cars,
            call_in_lap=self.call_in_lap,
            restart_lap=self.restart_lap,
        )
        plan.validate(
            self.race_laps,
            tuple(range(self.deploy_lap, self.restart_lap)),
        )
        return plan

    def to_v117_payload(
        self, *, queue_lap: int, release_lapped_cars: bool
    ) -> dict[str, Any]:
        """Return the exact safety_car object expected by the V117 round input."""
        plan = self.to_v98_plan(
            queue_lap=queue_lap,
            release_lapped_cars=release_lapped_cars,
        )
        return {
            "deploy_lap": plan.deploy_lap,
            "queue_lap": plan.queue_lap,
            "release_lapped_cars": plan.release_lapped_cars,
            "call_in_lap": plan.call_in_lap,
            "restart_lap": plan.restart_lap,
        }


def load_safety_car_candidates_v125(
    reference: Mapping[str, Any],
) -> tuple[SafetyCarCandidateV125, ...]:
    """Read V124 facts; incomplete/last-lap windows are not promoted to plans."""
    if reference.get("schema") != "jeu-f1-safety-car-reference-v124":
        raise ValueError("V125 requires a V124 Safety Car reference document")
    candidates = []
    for round_data in reference.get("grand_prix", []):
        gp = round_data.get("gp")
        for session in round_data.get("sessions", []):
            session_key = str(session.get("session_key", ""))
            race_laps = session.get("race_laps")
            if type(race_laps) is not int or race_laps < 2:
                continue
            for window in session.get("safety_car_windows", []):
                start = window.get("start_lap")
                call_in = window.get("end_lap")
                incident_id = window.get("incident_id")
                restart = call_in + 1 if type(call_in) is int else None
                if (
                    not isinstance(gp, str) or not gp
                    or type(start) is not int or type(call_in) is not int
                    or not isinstance(incident_id, str) or not incident_id
                    or not (1 <= start < call_in < restart <= race_laps)
                ):
                    continue
                candidates.append(SafetyCarCandidateV125(
                    gp=gp,
                    source_session_key=session_key,
                    incident_id=incident_id,
                    deploy_lap=start,
                    call_in_lap=call_in,
                    restart_lap=restart,
                    race_laps=race_laps,
                ))
    return tuple(candidates)


__all__ = [
    "SafetyCarCandidateV125",
    "load_safety_car_candidates_v125",
]
