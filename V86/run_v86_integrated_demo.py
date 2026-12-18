"""Reproducible 18-driver / 60-lap dry demonstration for V86 (synthetic inputs)."""
import csv
import json
from pathlib import Path
from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v86 import PitPlanV86, RaceCarV86, RaceConfigV86, simulate_integrated_race_v86

ROOT = Path(__file__).parent
with (ROOT / "V53_official_driver_roster.csv").open(encoding="utf-8-sig", newline="") as f:
    roster = list(csv.DictReader(f))
cars = []
for i, row in enumerate(roster, 1):
    cars.append(RaceCarV86(
        car_id=f"CAR-{i:02d}", profile=DriverProfileV51.from_mapping(row),
        base_lap_time_s=91.0 + (i % 6) * 0.045,
        initial_fuel_kg=110.0, starting_compound="Medium",
        crew_skill=70, pace_variation_s=0.012,
    ))
config = RaceConfigV86(
    race_laps=60,
    circuit=CircuitProfile("Synthetic 5 km reference circuit", 5.0),
    weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
    pit_lane_loss_s=20.0,
    safety_car_laps=(15, 16, 17),
    pit_plans=tuple(PitPlanV86(30, car.car_id, "Hard") for car in cars),
    seed=20261219,
)
result = simulate_integrated_race_v86(cars, config)

with (ROOT / "V86_demo_final_standings.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["position", "driver", "team", "elapsed_s", "gap_to_leader_s", "stops", "compound", "fuel_remaining_kg", "engine_health"])
    for r in result.final_standings:
        w.writerow([r.position, r.driver, r.team, r.elapsed_s, r.gap_to_leader_s, r.pit_stops, r.compound, r.fuel_remaining_kg, r.engine_health])
with (ROOT / "V86_demo_pit_events.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["lap", "car_id", "driver", "team", "compound_before", "compound_fitted", "tyre_change_s", "pit_lane_loss_s", "total_loss_s"])
    for r in result.pit_events:
        w.writerow([r.lap, r.car_id, r.driver, r.team, r.compound_before, r.compound_fitted, r.tyre_change_s, r.pit_lane_loss_s, r.total_loss_s])
with (ROOT / "V86_demo_lap_standings.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["lap", "position", "driver", "elapsed_s", "gap_to_leader_s", "last_lap_s", "rubber_remaining_percent", "compound", "fuel_remaining_kg", "engine_health", "driving_mode"])
    for r in result.lap_standings:
        w.writerow([r.lap, r.position, r.driver, r.elapsed_s, r.gap_to_leader_s, r.last_lap_s, r.rubber_remaining_percent, r.compound, r.fuel_remaining_kg, r.engine_health, r.last_driving_mode])
used_by_car = {c.car_id: {c.starting_compound} for c in cars}
for event in result.pit_events:
    used_by_car[event.car_id].add(event.compound_fitted)
summary = {
    "version": "V86", "status": "integrated_18_car_dry_race_prototype",
    "cars": len(cars), "laps": config.race_laps,
    "driver_decisions": len(result.decisions), "per_car_lap_physics_records": len(result.physics_ledger),
    "pit_events": len(result.pit_events), "safety_car_laps": list(config.safety_car_laps),
    "final_leader": result.final_standings[0].driver,
    "final_top6_gap_s": result.final_standings[5].gap_to_leader_s,
    "all_cars_used_two_slick_compounds": all(len(compounds) >= 2 for compounds in used_by_car.values()),
    "inputs_are_synthetic": True,
    "pit_lane_loss_s_input": config.pit_lane_loss_s,
    "circuit_name": config.circuit.name,
    "limitations": ["no wet/intermediate physics", "no full Safety Car peloton compression/restart", "no geometric passing windows", "engine risk is not a failure probability", "V40/V41 numeric calibration remains exploratory"],
}
(ROOT / "V86_demo_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))