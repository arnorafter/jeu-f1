"""V119 explicit-input execution path for a complete 18-GP season."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from f1_season_runner_v110 import run_and_publish_season_v110
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

def launch_season_v119(payload: Any, destination: str | Path) -> dict[str, Any]:
    """Run all 18 supplied plans; never invent inputs or overwrite a season."""
    target = Path(destination)
    if target.exists():
        raise FileExistsError("An active season dashboard already exists; archive it explicitly before launching another season")
    opponent_ai_summary = None
    if payload.get("opponent_ai_enabled") is True:
        from V257.opponent_ai_season_binding_v257 import prepare_opponent_ai_season_v257
        plans, opponent_ai = prepare_opponent_ai_season_v257(payload)
        opponent_ai_summary = {
            key: value for key, value in opponent_ai.items()
            if key != "practice_by_gp"
        }
    else:
        plans = build_season_plans_v117(payload)
        # Explicit non-AI setup path: bind the same approved V253 race penalty
        # when the caller supplies complete choices for all 18 drivers/GP.
        # Keep the legacy batch-simulation path unchanged when no setup map is
        # supplied; the interactive game must never silently invent choices.
        if "selected_setups_by_gp" in payload:
            from V253.live_season_setup_penalty_v253 import prepare_season_plans_v253
            plans = prepare_season_plans_v253(
                plans, payload["selected_setups_by_gp"], season=payload.get("season", 2027),
            )
    if tuple(plan.gp for plan in plans) != OFFICIAL_GPS or len(plans) != 18:
        raise ValueError("V119 requires the complete validated 18-GP calendar")
    published = run_and_publish_season_v110(plans, target)
    result = json.loads(published.dashboard_path.read_text(encoding="utf-8"))
    if result.get("completed_grands_prix") != 18 or result.get("grand_prix_order") != list(OFFICIAL_GPS):
        raise RuntimeError("V119 season export did not contain all 18 validated rounds")
    return {"status":"completed","simulation_started":True,"completed_grands_prix":18,
            "driver_count":18,"grand_prix_order":list(OFFICIAL_GPS),
            "dashboard":result,"opponent_ai":opponent_ai_summary,"message":"The 18 explicitly configured Grand Prix have been simulated and published."}

__all__ = ["launch_season_v119"]
