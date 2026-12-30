"""V301 — paired rain-sensitivity comparison against an explicit zero-intensity control.

The control still follows the V292 RAIN/NONE schedule; it is not a dry-weather
race. All intensities are caller-supplied exploratory inputs.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from V300.rain_sensitivity_v300 import run_rain_sensitivity_v300

VERSION = "V301"
CALIBRATION_STATUS = "EXPLORATORY_NOT_APPROVED"


class RainComparisonErrorV301(ValueError):
    """Invalid paired-comparison request."""


def _numeric_delta_tree(current: Any, control: Any) -> Any:
    if isinstance(current, Mapping) and isinstance(control, Mapping):
        return {
            key: _numeric_delta_tree(value, control[key])
            for key, value in current.items()
            if key in control
        }
    if (
        isinstance(current, (int, float))
        and not isinstance(current, bool)
        and isinstance(control, (int, float))
        and not isinstance(control, bool)
    ):
        return round(float(current) - float(control), 9)
    if current is None and control is None:
        return None
    return None


def run_paired_rain_comparison_v301(
    cars: Sequence[RaceCarV91],
    base_config: RaceConfigV91,
    weather_timeline: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    *,
    scenario_intensities: Sequence[float],
) -> dict[str, Any]:
    """Compare explicit scenarios to an explicit 0.0-intensity control."""
    if not isinstance(scenario_intensities, (list, tuple)):
        raise RainComparisonErrorV301("Scenario intensities must be a list or tuple")
    if 0.0 not in scenario_intensities:
        raise RainComparisonErrorV301(
            "Include an explicit 0.0 intensity control; no control is inserted automatically"
        )

    base = run_rain_sensitivity_v300(
        cars, base_config, weather_timeline,
        scenario_intensities=scenario_intensities,
    )
    control = next(
        (row for row in base["scenarios"] if row["rain_intensity_input"] == 0.0),
        None,
    )
    if control is None:
        raise RuntimeError("Explicit zero-intensity control was not produced")

    compared = []
    metric_sections = ("rainy_laps", "dry_laps", "overall")
    for row in base["scenarios"]:
        deltas = {
            section: _numeric_delta_tree(row[section], control[section])
            for section in metric_sections
        }
        compared.append({
            **row,
            "delta_vs_zero_intensity_control": deltas,
            "is_zero_intensity_control": row["rain_intensity_input"] == 0.0,
        })

    return {
        "version": VERSION,
        "calibration_status": CALIBRATION_STATUS,
        "control_definition": "same V292 RAIN/NONE laps with explicit V40 intensity 0.0",
        "control_is_not_a_dry_weather_baseline": True,
        "control_intensity_was_explicitly_supplied": True,
        "production_parameters_changed": False,
        "track_wetness_converted": False,
        "wet_compounds_enabled": False,
        "scenario_count": len(compared),
        "scenarios": compared,
    }


__all__ = [
    "VERSION", "CALIBRATION_STATUS", "RainComparisonErrorV301",
    "run_paired_rain_comparison_v301",
]
