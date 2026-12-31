"""V343 — lap-by-lap wet-weather tyre-window scenario analysis.

This is decision support only. It reuses the approved V255 wetness windows,
does not infer rainfall intensity from track wetness, and does not claim that
intermediate/full-wet compound physics or pit strategy is integrated.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

from V255.wet_tyre_windows_v255 import TYRE_WINDOWS, TRANSITION_BANDS

VERSION = "V343"
_LABELS = {"DRY": "SLICK", "INTERMEDIATE": "INTERMEDIATE", "WET": "WET"}


class WetTyreScenarioErrorV343(ValueError):
    """Invalid or incomplete lap-by-lap wet-weather scenario."""


def _distance(value: float, window: tuple[int, int]) -> float:
    low, high = window
    return float(low - value if value < low else value - high if value > high else 0.0)


def _candidates(value: float) -> tuple[str, ...]:
    for low, high, pair in TRANSITION_BANDS:
        if low < value < high:
            distances = {name: _distance(value, TYRE_WINDOWS[name]) for name in pair}
            best = min(distances.values())
            return tuple(_LABELS[name] for name in pair if abs(distances[name] - best) <= 1e-9)
    for name, (low, high) in TYRE_WINDOWS.items():
        if low <= value <= high:
            return (_LABELS[name],)
    raise WetTyreScenarioErrorV343("track_wetness must remain on the approved 0..100 scale")


def analyse_wet_tyre_scenario_v343(
    gp: str,
    timeline: Mapping[str, Any] | Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Classify lap wetness into candidate tyre windows without inventing physics.

    Rainfall describes current precipitation; track_wetness describes retained
    water. They are intentionally kept separate so a drying lap can remain wet.
    """
    if not isinstance(gp, str) or not gp.strip():
        raise WetTyreScenarioErrorV343("gp must be a non-empty Grand Prix label")
    rows = timeline.get("timeline") if isinstance(timeline, Mapping) else timeline
    if not isinstance(rows, (list, tuple)) or not rows:
        raise WetTyreScenarioErrorV343("timeline must contain at least one lap")
    if isinstance(timeline, Mapping) and timeline.get("gp") not in (None, gp):
        raise WetTyreScenarioErrorV343("timeline GP does not match the requested GP")

    laps = []
    transitions = []
    previous = None
    for expected_lap, row in enumerate(rows, 1):
        if not isinstance(row, Mapping) or type(row.get("lap")) is not int or row["lap"] != expected_lap:
            raise WetTyreScenarioErrorV343("timeline laps must be contiguous and start at lap 1")
        wetness = row.get("track_wetness")
        if isinstance(wetness, bool) or not isinstance(wetness, (int, float)):
            raise WetTyreScenarioErrorV343(f"lap {expected_lap}: track_wetness must be numeric")
        try:
            valid = math.isfinite(wetness) and 0 <= wetness <= 100
        except (OverflowError, TypeError, ValueError):
            valid = False
        if not valid:
            raise WetTyreScenarioErrorV343(f"lap {expected_lap}: track_wetness must be finite and within 0..100")
        rainfall = row.get("rainfall")
        if rainfall not in ("RAIN", "NONE"):
            raise WetTyreScenarioErrorV343(f"lap {expected_lap}: rainfall must be RAIN or NONE")

        candidates = _candidates(float(wetness))
        if previous is not None and candidates != previous:
            transitions.append({
                "after_lap": expected_lap - 1,
                "from_candidates": list(previous),
                "to_candidates": list(candidates),
            })
        laps.append({
            "lap": expected_lap,
            "rainfall": rainfall,
            "track_wetness": round(float(wetness), 2),
            "candidate_compounds": list(candidates),
            "decision_status": "AMBIGUOUS" if len(candidates) > 1 else "WINDOW_MATCH",
            "source_condition": row.get("condition"),
        })
        previous = candidates

    return {
        "version": VERSION,
        "gp": gp,
        "lap_count": len(laps),
        "approved_wetness_windows": {name: list(bounds) for name, bounds in TYRE_WINDOWS.items()},
        "transition_bands": [
            {"open_interval": [low, high], "between": list(pair)}
            for low, high, pair in TRANSITION_BANDS
        ],
        "laps": laps,
        "compound_candidate_transition_count": len(transitions),
        "compound_candidate_transitions": transitions,
        "rainfall_and_track_wetness_are_separate_inputs": True,
        "wet_compound_physics_integrated": False,
        "temperature_suitability_assessed": False,
        "pit_strategy_generated": False,
        "lap_time_delta_calculated": False,
        "final_compound_choice_available": False,
        "status": "SCENARIO_ANALYSIS_ONLY",
    }


__all__ = ["VERSION", "WetTyreScenarioErrorV343", "analyse_wet_tyre_scenario_v343"]
