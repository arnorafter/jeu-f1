"""V463 — deterministic live replay scene selection for duel and incident events.

A scene is presentation only. It never creates a sporting outcome or incident.
"""
from __future__ import annotations

from typing import Any, Mapping

SCENES = {
    "OVERTAKE_CONFIRMED": "OVERTAKE",
    "DEFENCE_CONFIRMED": "DEFENCE",
    "DUEL_DEFENDED": "DEFENCE",
    "INCIDENT": "INCIDENT",
}


def build_replay_scene_v463(event: Mapping[str, Any]) -> dict[str, Any] | None:
    if not isinstance(event, Mapping):
        raise ValueError("V463 replay event must be a mapping")
    kind = event.get("kind")
    if kind not in SCENES:
        return None
    facts = event.get("facts", {})
    if not isinstance(facts, Mapping):
        raise ValueError("V463 event facts must be a mapping")
    scene = SCENES[kind]
    incident_kind = str(facts.get("kind", "")).upper() if scene == "INCIDENT" else ""
    if scene == "INCIDENT" and incident_kind == "COLLISION":
        scene = "CONTACT"
    return {
        "scene": scene,
        "lap": facts.get("lap", event.get("lap")),
        "attacker_id": facts.get("attacker_id"),
        "defender_id": facts.get("defender_id"),
        "driver_names": tuple(facts.get("driver_names", ())),
        "car_ids": tuple(facts.get("car_ids", ())),
        "result": (
            "PASS_COMPLETED" if scene == "OVERTAKE" else
            "DEFENDED" if scene == "DEFENCE" else
            "CONTACT_RECORDED" if scene == "CONTACT" else
            "INCIDENT_RECORDED"
        ),
        "sporting_outcome_inferred": False,
        "collision_invented": False,
    }


__all__ = ["build_replay_scene_v463"]
