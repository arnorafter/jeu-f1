import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'v120'/'deps'))
sys.path.insert(0,str(ROOT/'v120'/'src'))
from f1_race_report_v120 import generate_race_report_v120

class V120RaceReportTests(unittest.TestCase):
 def test_rejects_missing_qualifying_or_race_records(self):
  with self.assertRaises(ValueError):
   generate_race_report_v120({'qualifying':{'classification':[]},'race':{'final_standings':[]}},circuit_id='monza')
if __name__=='__main__':unittest.main()
