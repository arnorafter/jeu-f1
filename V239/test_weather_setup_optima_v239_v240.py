import copy, unittest
from V239.weather_setup_optima_v239_v240 import build_next_weather_season, build_weather_history
from V239.seed_weather_data import WET_2027, SOAKED_2027
class WeatherSetupTests(unittest.TestCase):
 def test_both_weather_conditions_cover_18_by_8(self):
  for s in (WET_2027,SOAKED_2027):
   self.assertEqual(len(s["circuits"]),18)
   self.assertEqual(sum(len(c["targets"]) for c in s["circuits"]),144)
 def test_wet_has_more_downforce_than_dry(self):
  for c in WET_2027["circuits"]:
   self.assertTrue(all(t["weather_adjustment_points"]>0 for t in c["targets"] if t["parameter"] in ("front_wing","rear_wing")))
 def test_soaked_is_stronger_than_wet(self):
  wet={c["gp"]:{t["parameter"]:t["optimal_value"] for t in c["targets"]} for c in WET_2027["circuits"]}
  for c in SOAKED_2027["circuits"]:
   vals={t["parameter"]:t["optimal_value"] for t in c["targets"]}
   self.assertGreater(vals["front_wing"],wet[c["gp"]]["front_wing"])
   self.assertGreater(vals["rear_wing"],wet[c["gp"]]["rear_wing"])
   self.assertGreater(vals["ride_height"],wet[c["gp"]]["ride_height"])
 def test_yearly_changes_are_two_to_eight_for_each_control(self):
  for seed in (WET_2027,SOAKED_2027):
   history=build_weather_history(seed,2032)
   for old,new in zip(history,history[1:]):
    before={c["gp"]:{t["parameter"]:t["optimal_value"] for t in c["targets"]} for c in old["circuits"]}
    for c in new["circuits"]:
     for t in c["targets"]:
      d=t["optimal_value"]-before[c["gp"]][t["parameter"]]
      self.assertIn(abs(d),range(2,9))
 def test_previous_season_is_immutable_and_deterministic(self):
  for seed in (WET_2027,SOAKED_2027):
   old=copy.deepcopy(seed); a=build_next_weather_season(seed,2028); b=build_next_weather_season(seed,2028)
   self.assertEqual(a,b); self.assertEqual(seed,old)
 def test_skipped_year_rejected(self):
  with self.assertRaises(ValueError): build_next_weather_season(WET_2027,2029)
if __name__=="__main__": unittest.main()
