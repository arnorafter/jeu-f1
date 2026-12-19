import csv
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_vehicle_potential_v92 import calculate_vehicle_potential_v92
import f1_integrated_race_v93
from f1_integrated_race_v93 import simulate_integrated_race_v93

ROOT=Path(__file__).resolve().parents[1]
ROSTER=ROOT/"V91"/"V53_official_driver_roster.csv"

def official_cars():
    with ROSTER.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    cars=[]
    for i,row in enumerate(rows,1):
        cars.append(RaceCarV91(f"CAR-{i:02d}",DriverProfileV51.from_mapping(row),
            91.0+(i%6)*.04,110.0,"Medium",crew_skill=70,pace_variation_s=0.0))
    return cars

class V93FullRaceIntegrationTests(unittest.TestCase):
    def test_adapter_passes_exact_v92_adjusted_base_times_to_v91(self):
        cars=official_cars()
        config=RaceConfigV91(race_laps=3,circuit=CircuitProfile("Adapter contract",5.0),
            pit_plans=tuple(PitPlanV91(2,c.car_id,"Soft") for c in cars))
        captured={}
        sentinel=object()

        def capture(prepared_cars, received_config):
            captured["cars"]=tuple(prepared_cars)
            captured["config"]=received_config
            return sentinel

        with patch.object(f1_integrated_race_v93,"simulate_integrated_race_v91",side_effect=capture):
            out=simulate_integrated_race_v93(cars,config,"Abu Dhabi")

        self.assertIs(out.result,sentinel)
        self.assertIs(captured["config"],config)
        prepared={c.car_id:c for c in captured["cars"]}
        self.assertEqual(set(prepared),{c.car_id for c in cars})
        for original in cars:
            gain=calculate_vehicle_potential_v92("Abu Dhabi",original.profile.team).total_gain_s_per_lap
            expected=original.base_lap_time_s-gain
            self.assertAlmostEqual(prepared[original.car_id].base_lap_time_s,expected,places=12)
            self.assertNotEqual(prepared[original.car_id].base_lap_time_s,original.base_lap_time_s)
        self.assertEqual({p.team for p in out.vehicle_potentials},
                         {"Ferrari","McLaren","Mercedes","Benetton","Williams","Red Bull"})

    def test_real_18_car_race_uses_v92_potential_and_v91_physics(self):
        cars=official_cars()
        config=RaceConfigV91(race_laps=4,circuit=CircuitProfile("Synthetic dry integration",5.0),
            weather=Weather(air_temp_c=22.0,track_temp_c=30.0),pit_lane_loss_s=18.0,
            pit_plans=tuple(PitPlanV91(2,c.car_id,"Soft") for c in cars),
            safety_car_laps=(3,),seed=20261219)
        out=simulate_integrated_race_v93(cars,config,"Abu Dhabi")
        self.assertEqual(len(out.result.final_standings),18)
        self.assertEqual(len(out.result.physics_ledger),72)
        self.assertEqual(len(out.result.decisions),72)
        self.assertEqual(len(out.result.pit_events),18)
        self.assertEqual(len(out.vehicle_potentials),6)
        self.assertTrue(all(x.safety_car for x in out.result.physics_ledger if x.lap==3))
        for old in cars:
            self.assertTrue(any(p.team==old.profile.team for p in out.vehicle_potentials))

    def test_full_race_is_reproducible_and_inputs_are_not_mutated(self):
        cars=official_cars()
        config=RaceConfigV91(race_laps=3,circuit=CircuitProfile("Synthetic replay",5.0),
            weather=Weather(air_temp_c=22.0,track_temp_c=30.0),
            pit_plans=tuple(PitPlanV91(2,c.car_id,"Hard") for c in cars),
            seed=77)
        a=simulate_integrated_race_v93(cars,config,"Monza")
        b=simulate_integrated_race_v93(cars,config,"Monza")
        self.assertEqual(a.result.final_standings,b.result.final_standings)
        self.assertEqual(a.result.pit_events,b.result.pit_events)
        self.assertTrue(all(c.base_lap_time_s==91.0+(i%6)*.04 for i,c in enumerate(cars,1)))

    def test_invalid_gp_fails_before_simulation(self):
        cars=official_cars()
        config=RaceConfigV91(race_laps=3,circuit=CircuitProfile("Synthetic",5.0),
            pit_plans=tuple(PitPlanV91(2,c.car_id,"Soft") for c in cars))
        with self.assertRaisesRegex(ValueError,"Unknown GP"):
            simulate_integrated_race_v93(cars,config,"Unknown GP")

if __name__=="__main__": unittest.main()
