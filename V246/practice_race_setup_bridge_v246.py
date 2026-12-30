"""V246 — expose the setup pipeline and whether this response used it.

V236 provides practice feedback. V257 combines explicit human settings with
rival decisions and calls V253 before V119 receives the race plans. This status
must distinguish that available integration from an individual response that
did not include a complete player setup payload.
"""
from __future__ import annotations

from typing import Any

from V245.setup_optima_readiness_v245 import build_setup_optima_readiness_report_v245

VERSION = "V246"


def build_practice_race_setup_status_v246(*, race_setup_bound: bool = False) -> dict[str, Any]:
    """Return player-safe setup capability status without exposing hidden optima."""
    readiness = build_setup_optima_readiness_report_v245()
    calibration_ready = bool(readiness["ready_for_penalty_calculation"])
    applied = calibration_ready and race_setup_bound
    return {
        "version": VERSION,
        "free_practice_feedback_available": True,
        "shared_targets_loaded": readiness["shared_targets_loaded"],
        "engine_targets_required": readiness["engine_targets_required"],
        "engine_targets_approved": readiness["engine_targets_approved"],
        "engine_calibration_status": readiness["engine_calibration_status"],
        "setup_penalty_calculation_available": calibration_ready,
        "setup_penalty_applied_to_race": applied,
        "race_engine_integration": "V253_BOUND_VIA_V257_TO_V119" if calibration_ready else "BLOCKED_ENGINE_CALIBRATION",
        "hidden_optima_exposed": False,
        "message": (
            "Les réglages explicites des 18 pilotes ont été résolus par V253 et "
            "raccordés aux plans de course V119 pour cette validation."
            if applied else
            "Le raccord V253 → V257 → V119 est disponible. Il n'est appliqué à cette "
            "validation que si les 54 fiches joueur sont complètes et transmises ; "
            "les optima restent cachés."
            if calibration_ready else
            "Les essais libres fournissent leurs indications. Le calcul du temps "
            "perdu ou gagné attend encore la validation des modes moteur pour la "
            "qualification et la course ; il n'est pas appliqué aux chronos."
        ),
    }


def attach_practice_race_setup_status_v246(result: dict[str, Any]) -> dict[str, Any]:
    """Add contextual status to an API response without mutating its input."""
    if not isinstance(result, dict):
        raise TypeError("V246 can only extend a JSON object response")
    opponent = result.get("opponent_ai")
    race_setup_bound = (
        isinstance(opponent, dict)
        and opponent.get("all_18_drivers_have_approved_race_setup_penalty") is True
    )
    enriched = dict(result)
    enriched["setup_integration"] = build_practice_race_setup_status_v246(
        race_setup_bound=race_setup_bound
    )
    return enriched


__all__ = [
    "VERSION", "build_practice_race_setup_status_v246",
    "attach_practice_race_setup_status_v246",
]
