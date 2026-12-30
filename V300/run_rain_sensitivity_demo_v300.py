"""Generate a small, reproducible V300 sensitivity report for CI artifacts."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import PitPlanV91, RaceCarV91, RaceConfigV91
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V300.rain_sensitivity_v300 import run_rain_sensitivity_v300

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def build_official_grid() -> list[RaceCarV91]:
    with ROSTER.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [
        RaceCarV91(
            car_id=f"CAR-{index:02d}",
            profile=DriverProfileV51.from_mapping(row),
            base_lap_time_s=91.0 + (index % 6) * 0.04,
            initial_fuel_kg=110.0,
            starting_compound="Medium",
            crew_skill=70,
            pace_variation_s=0.0,
        )
        for index, row in enumerate(rows, 1)
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cars = build_official_grid()
    config = RaceConfigV91(
        race_laps=4,
        circuit=CircuitProfile("V300 controlled sensitivity study", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0, rain_intensity=0.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )
    timeline = generate_race_weather_v292(
        "Abu Dhabi", 4, 2942026, rain_override=True
    )
    report = run_rain_sensitivity_v300(
        cars, config, timeline, scenario_intensities=(0.25, 0.5, 0.75)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "version": report["version"],
        "calibration_status": report["calibration_status"],
        "rain_laps": report["scenarios"][0]["rain_laps"],
        "scenarios": [
            {
                "rain_intensity_input": scenario["rain_intensity_input"],
                "coverage": scenario["coverage"],
                "rainy_laps": scenario["rainy_laps"],
                "dry_laps": scenario["dry_laps"],
                "overall": scenario["overall"],
            }
            for scenario in report["scenarios"]
        ],
        "production_parameters_changed": report["production_parameters_changed"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
