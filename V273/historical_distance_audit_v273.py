"""V273 — compare 2024 observed race laps with the 18-circuit geometry.

This is evidence for a later distance-policy decision, not a game setting.
Historical laps and implied kilometres are never copied into V117 race plans.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V271.race_distance_reference_v271 import build_race_distance_reference_v271

VERSION = "V273"
SOURCE_YEAR = 2024
DEFAULT_REFERENCE = Path(__file__).resolve().parents[1] / "data" / "openf1-race-2024-reference.json"


def build_historical_distance_audit_v273(
    reference_path: str | Path = DEFAULT_REFERENCE,
) -> dict[str, Any]:
    """Compare historical 2024 race lap counts to geometry without setting game laps."""
    try:
        payload = json.loads(Path(reference_path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("V273 historical OpenF1 reference is unavailable or invalid") from error

    if not isinstance(payload, dict) or payload.get("schema") != "jeu-f1-historical-race-reference-v123":
        raise ValueError("V273 expected the committed V123 historical reference schema")
    if payload.get("source_year") != SOURCE_YEAR:
        raise ValueError("V273 requires the 2024 historical reference")
    policy = payload.get("usage_policy")
    if not isinstance(policy, dict) or policy.get("mode") != "historical_reference_only":
        raise ValueError("V273 historical source policy is missing or invalid")

    historical = payload.get("grand_prix")
    if not isinstance(historical, list):
        raise ValueError("V273 historical Grand Prix records are missing")
    by_gp = {}
    for item in historical:
        if not isinstance(item, dict) or item.get("gp") not in OFFICIAL_GPS:
            raise ValueError("V273 historical reference contains an unknown Grand Prix")
        gp = item["gp"]
        if gp in by_gp:
            raise ValueError(f"V273 duplicate historical reference for {gp}")
        by_gp[gp] = item
    if set(by_gp) != set(OFFICIAL_GPS):
        raise ValueError("V273 historical evidence must explicitly cover all 18 game Grand Prix")

    geometry = build_race_distance_reference_v271()
    rows = []
    for track in geometry:
        item = by_gp[track["gp"]]
        laps = item.get("observed_race_laps_median")
        if item.get("status") == "historical_reference_available":
            if (isinstance(laps, bool) or not isinstance(laps, (int, float))
                    or not math.isfinite(laps) or laps < 1):
                raise ValueError(f"V273 invalid observed 2024 race laps for {track['gp']}")
            sessions = item.get("race_session_count")
            if type(sessions) is not int or sessions < 1:
                raise ValueError(f"V273 invalid historical race session count for {track['gp']}")
            implied_km = round(track["lap_length_km"] * float(laps), 6)
            rows.append({
                "gp": track["gp"],
                "lap_length_km": track["lap_length_km"],
                "source_year": SOURCE_YEAR,
                "historical_race_sessions": sessions,
                "observed_race_laps_median": laps,
                "historical_implied_distance_km": implied_km,
                "game_race_laps": None,
                "game_race_distance_km": None,
                "status": "historical_comparison_only_not_approved_game_input",
            })
        elif item.get("status") == "no_2024_historical_reference":
            if laps is not None:
                raise ValueError(f"V273 missing historical circuit {track['gp']} unexpectedly has lap data")
            rows.append({
                "gp": track["gp"],
                "lap_length_km": track["lap_length_km"],
                "source_year": SOURCE_YEAR,
                "historical_race_sessions": 0,
                "observed_race_laps_median": None,
                "historical_implied_distance_km": None,
                "game_race_laps": None,
                "game_race_distance_km": None,
                "status": "no_2024_reference_geometry_only",
            })
        else:
            raise ValueError(f"V273 unsupported historical status for {track['gp']}")

    return {
        "version": VERSION,
        "source": payload.get("source"),
        "source_year": SOURCE_YEAR,
        "source_policy": "historical_reference_only",
        "game_policy_changed": False,
        "race_simulation_started": False,
        "grand_prix_count": len(rows),
        "historical_reference_count": sum(row["historical_race_sessions"] > 0 for row in rows),
        "missing_historical_reference_count": sum(row["historical_race_sessions"] == 0 for row in rows),
        "rows": rows,
        "message": (
            "2024 observed race laps are shown only as historical evidence. "
            "They do not assign game race laps or race distance; an approved "
            "game distance policy is still required for all 18 Grand Prix."
        ),
    }


__all__ = ["build_historical_distance_audit_v273"]
