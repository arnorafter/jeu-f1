"""V330 — bind the final 18-circuit decision to the live race engine."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

DECISION_FILE = Path(__file__).resolve().parents[1] / "V329" / "final_18_circuit_geometry_decision_v329.json"
ALIASES = {
    "Mexique": "Mexico", "Brésil": "Brazil", "Australie": "Australia",
    "Espagne": "Espagne", "Autriche": "Autriche", "Japon": "Japon",
    "Belgique": "Belgique", "Bahreïn": "Bahreïn", "États-Unis": "États-Unis",
    "Chine": "Chine",
}


def load_final_circuit_decisions_v330() -> dict[str, dict[str, Any]]:
    payload = json.loads(DECISION_FILE.read_text(encoding="utf-8"))
    if payload.get("version") != "V329" or len(payload.get("circuits", [])) != 18:
        raise ValueError("V330 requires the definitive V329 decision for exactly 18 circuits")
    decisions: dict[str, dict[str, Any]] = {}
    for row in payload["circuits"]:
        name = ALIASES.get(row["circuit"], row["circuit"])
        if name in decisions or not isinstance(row.get("accepted_geometry_length_m"), (int, float)):
            raise ValueError(f"V330 invalid or duplicate circuit decision: {name}")
        if row.get("geometry_decision") != "ACCEPTED_FOR_GAMEPLAY":
            raise ValueError(f"V330 circuit is not accepted for gameplay: {name}")
        decisions[name] = {
            "decision_version": "V329",
            "accepted_for_gameplay": True,
            "accepted_geometry_length_m": float(row["accepted_geometry_length_m"]),
            "distance_status": row["distance_status"],
            "six_feature_distances_m": row.get("six_feature_distances"),
        }
    if set(decisions) != set(OFFICIAL_GPS):
        missing = sorted(set(OFFICIAL_GPS) - set(decisions))
        extra = sorted(set(decisions) - set(OFFICIAL_GPS))
        raise ValueError(f"V330 calendar mismatch; missing={missing}, extra={extra}")
    return decisions


def attach_circuit_decisions_v330(payload: dict[str, Any]) -> dict[str, Any]:
    """Add final circuit acceptance metadata without changing lap-time calculations."""
    decisions = load_final_circuit_decisions_v330()
    enriched = dict(payload)
    enriched["circuit_decision_version"] = "V329"
    enriched["accepted_circuit_count"] = len(decisions)

    def enrich(row: dict[str, Any]) -> dict[str, Any]:
        result = dict(row)
        gp = result.get("gp")
        if gp not in decisions:
            raise ValueError(f"V330 engine result has no final circuit decision: {gp!r}")
        result["circuit_decision"] = decisions[gp]
        return result

    if isinstance(enriched.get("results"), list):
        enriched["results"] = [enrich(row) for row in enriched["results"]]
    if isinstance(enriched.get("result"), dict):
        enriched["result"] = enrich(enriched["result"])
    if isinstance(enriched.get("base"), dict):
        enriched["base"] = enrich(enriched["base"])
    enriched["circuit_decisions"] = decisions
    return enriched


__all__ = ["load_final_circuit_decisions_v330", "attach_circuit_decisions_v330"]
