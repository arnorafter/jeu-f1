"""V246 — expose exactly what the setup pipeline currently does and does not do.

Free-practice information is available. The penalty calculator can only become
available after all approved session-specific engine targets exist. Even then,
race-engine application is a separate integration step and is not claimed here.
"""
from __future__ import annotations

from typing import Any

from V245.setup_optima_readiness_v245 import build_setup_optima_readiness_report_v245

VERSION = "V246"


def build_practice_race_setup_status_v246() -> dict[str, Any]:
    readiness = build_setup_optima_readiness_report_v245()
    calibration_ready = bool(readiness["ready_for_penalty_calculation"])
    return {
        "version": VERSION,
        "free_practice_feedback_available": True,
        "shared_targets_loaded": readiness["shared_targets_loaded"],
        "engine_targets_required": readiness["engine_targets_required"],
        "engine_targets_approved": readiness["engine_targets_approved"],
        "engine_calibration_status": readiness["engine_calibration_status"],
        "setup_penalty_calculation_available": calibration_ready,
        "setup_penalty_applied_to_race": False,
        "race_engine_integration": "V253_AVAILABLE_NOT_BOUND_TO_V119",
        "hidden_optima_exposed": False,
        "message": (
            "Les essais libres fournissent leurs indications. V253 sait appliquer le malus "
            "à chaque tour dans le moteur de saison ; le lanceur V119 doit encore "
            "recevoir les réglages choisis pour chaque pilote."
            if calibration_ready else
            "Les essais libres fournissent leurs indications. Le calcul du temps "
            "perdu ou gagné attend la validation des deux modes moteur pour chaque "
            "circuit et météo ; il n'est pas encore appliqué aux chronos de course."
        ),
    }


def attach_practice_race_setup_status_v246(result: dict[str, Any]) -> dict[str, Any]:
    """Add the same player-safe status to an existing API response."""
    if not isinstance(result, dict):
        raise TypeError("V246 can only extend a JSON object response")
    enriched = dict(result)
    enriched["setup_integration"] = build_practice_race_setup_status_v246()
    return enriched


__all__ = [
    "VERSION", "build_practice_race_setup_status_v246",
    "attach_practice_race_setup_status_v246",
]
