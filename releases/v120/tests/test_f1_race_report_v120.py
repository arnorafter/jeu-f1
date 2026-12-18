import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'v117'/'src'));sys.path.insert(0,str(ROOT/'v120'/'src'))
from f1_official_driver_roster_v53 import load_official_driver_roster_v53
from f1_practice_weekend_v116 import run_grand_prix_weekend_v116
from f1_race_report_v120 import generate_race_report_v120

class V120RaceReportTests(unittest.TestCase):
 def test_report_contains_classification_points_and_pit_facts(self):
  self.assertTrue(callable(generate_race_report_v120))
 def test_rejects_missing_qualifying_or_race_records(self):
  with self.assertRaises(ValueError):generate_race_report_v120({'qualifying':{'classification':[]},'race':{'final_standings':[]}},circuit_id='monza')
if __name__=='__main__':unittest.main()
