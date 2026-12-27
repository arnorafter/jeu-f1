"""V276 — launch and publish a complete season with explicit per-GP race fuel."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from f1_season_runner_v110 import run_and_publish_season_v110
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V275.race_fuel_season_integration_v275 import apply_race_fuel_to_plans_v275

def launch_season_with_race_fuel_v276(payload: Any, destination: str | Path, *, root: str | None = None) -> dict[str, Any]:
    """Run all 18 configured GPs with explicit fuel, preserving no-overwrite."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("V276 unsupported season fuel input schema")
    target = Path(destination)
    if target.exists():
        raise FileExistsError("A season dashboard already exists; archive it explicitly before launching another season")
    season_payload = payload.get("season")
    opponent_ai_summary = None
    if isinstance(season_payload, dict) and season_payload.get("opponent_ai_enabled") is True:
        from V257.opponent_ai_season_binding_v257 import prepare_opponent_ai_season_v257
        plans, opponent_ai_summary = prepare_opponent_ai_season_v257(season_payload, root=root)
        opponent_ai_summary = {key: value for key, value in opponent_ai_summary.items() if key != "practice_by_gp"}
    else:
        plans = build_season_plans_v117(season_payload)
    if tuple(plan.gp for plan in plans) != OFFICIAL_GPS or len(plans) != 18:
        raise ValueError("V276 requires the complete validated 18-GP calendar")
    fuelled_plans = apply_race_fuel_to_plans_v275(plans, payload.get("race_fuel"))
    published = run_and_publish_season_v110(fuelled_plans, target)
    result = json.loads(published.dashboard_path.read_text(encoding="utf-8"))
    if (result.get("completed_grands_prix") != 18 or result.get("grand_prix_order") != list(OFFICIAL_GPS)
        or len(result.get("rounds", [])) != 18
        or any(len(item.get("classification", [])) != 18 for item in result.get("rounds", []))):
        raise RuntimeError("V276 season export did not contain all 18 complete classifications")
    return {"status":"completed","simulation_started":True,"completed_grands_prix":18,"driver_count":18,
            "grand_prix_order":list(OFFICIAL_GPS),"dashboard":result,"opponent_ai":opponent_ai_summary,
            "message":"All 18 explicitly configured Grand Prix were simulated and published."}

__all__ = ["launch_season_with_race_fuel_v276"]
