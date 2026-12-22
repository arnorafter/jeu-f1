"""V171 source contract: 18 game drivers and 18 circuit evidence records."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

MANIFEST_PATH = Path(__file__).with_name("source_contract_v171.json")
DIRECT_TRAITS = (
    "braking_performance", "braking_mastery", "fast_corner_performance",
    "slow_corner_performance", "acceleration_performance", "acceleration_mastery",
)

def load_manifest_v171(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))

def audit_source_contract_v171(manifest: dict[str, Any]) -> dict[str, Any]:
    teams = manifest["game_roster"]
    drivers = [name for team in teams for name in team["drivers"]]
    circuits = manifest["circuits"]
    statuses = [row["telemetry_status"] for row in circuits]
    if len(teams) != 6 or any(len(team["drivers"]) != 3 for team in teams):
        raise ValueError("Expected exactly six teams with three game drivers each")
    if len(drivers) != 18 or len(set(drivers)) != 18:
        raise ValueError("Expected 18 unique game drivers")
    if len(circuits) != 18 or [row["round"] for row in circuits] != list(range(1, 19)):
        raise ValueError("Expected the 18 ordered championship circuits")
    if tuple(manifest["six_direct_lap_time_characteristics"]) != DIRECT_TRAITS:
        raise ValueError("Direct driver characteristics contract has changed")
    counts = {status: statuses.count(status) for status in set(statuses)}
    if counts != {"continuous": 13, "aggregate_only": 3, "no_telemetry": 2}:
        raise ValueError(f"Unexpected V66 evidence coverage: {counts}")
    if any(row["race_sim_ready"] for row in circuits):
        raise ValueError("V66 marks all 18 circuits as not race-simulation-ready")
    score_status = manifest["pilot_score_source_status"]
    if score_status["current_roster_file_has_six_direct_scores"] or score_status["six_direct_scores_joined"]:
        raise ValueError("The 12-trait roster cannot stand in for the six validated direct scores")
    return {
        "game_drivers":len(drivers),"teams":len(teams),"circuits":len(circuits),
        "continuous_telemetry":counts["continuous"],"aggregate_only":counts["aggregate_only"],
        "no_telemetry":counts["no_telemetry"],"direct_traits":len(DIRECT_TRAITS),
        "direct_score_source_joined":False,"lap_time_calculation_enabled":False,
        "qualification_characteristic_started":False,
    }

__all__ = ["DIRECT_TRAITS","load_manifest_v171","audit_source_contract_v171"]
