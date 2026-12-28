import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'v120'/'deps'))
sys.path.insert(0,str(ROOT/'v120'/'src'))
from f1_season_calendar_v120 import *

def race(order=None):
 order=order or list(range(1,19));rows=[]
 for pos,n in enumerate(order,1):
  rows.append({'car_id':f'CAR-{n:02d}','driver':f'Driver {n}','team':f'Team {(n-1)//3+1}','position':pos})
 return {'final_standings':rows}

class V120SeasonCalendarTests(unittest.TestCase):
 def setUp(self):self.schedule=list(reversed(GAME_CIRCUITS_18));self.season=create_season_calendar_v120('2027',self.schedule)
 def test_keeps_user_supplied_schedule_order(self):
  self.assertEqual([x['circuit_id'] for x in self.season['schedule']],self.schedule)
  self.assertEqual(get_next_round_v120(self.season)['circuit_id'],self.schedule[0])
 def test_requires_exact_18_unique_valid_circuits(self):
  with self.assertRaises(ValueError):create_season_calendar_v120('2027',self.schedule[:17])
  with self.assertRaises(ValueError):create_season_calendar_v120('2027',self.schedule[:-1]+[self.schedule[0]])
  with self.assertRaises(ValueError):create_season_calendar_v120('2027',self.schedule[:-1]+['monaco'])
 def test_rounds_are_sequential_and_circuit_matched(self):
  with self.assertRaises(ValueError):record_round_v120(self.season,2,self.schedule[1],race())
  with self.assertRaises(ValueError):record_round_v120(self.season,1,self.schedule[1],race())
 def test_accumulates_full_18_round_season(self):
  state=self.season
  for n,circuit in enumerate(self.schedule,1):state=record_round_v120(state,n,circuit,race())
  self.assertEqual(state['status'],'COMPLETED');self.assertIsNone(get_next_round_v120(state))
  standings=get_season_standings_v120(state)
  self.assertEqual(standings['race_count'],18)
  self.assertEqual(len(standings['driver_standings']),18)
  self.assertEqual(len(standings['constructor_standings']),6)
  self.assertEqual(sum(x['points'] for x in standings['driver_standings']),18*26)
 def test_rejects_duplicate_final_positions(self):
  bad=race();bad['final_standings'][1]['position']=1
  with self.assertRaises(ValueError):record_round_v120(self.season,1,self.schedule[0],bad)
if __name__=='__main__':unittest.main()
