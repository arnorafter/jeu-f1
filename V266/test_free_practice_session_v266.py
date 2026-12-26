import unittest
from V266.free_practice_session_v266 import (
    FreePracticeSessionError, validate_practice_sessions_v266,
    build_public_practice_classification_v266,
)

def choices():
    return [{"session":i,"programme":"race" if i%2 else "qualifying",
             "fuel_percent":(10,25,50,100)[i-1],"tyre_compound":("soft","medium","hard")[i-1]}
            for i in range(1,4)]

def rows():
    return [{"driver_id":f"D{i:02d}","driver":f"Driver {i:02d}","team":f"Team {i//3}",
             "tyre_compound":("soft","medium","hard")[i%3],
             "elapsed_s":None if i==17 else 90.0+i/100,
             "last_lap_s":None if i==17 else 90.1+i/100,
             "programme":"qualifying","fuel_percent":10} for i in range(18)]

class FreePracticeSessionV266Tests(unittest.TestCase):
    def test_three_sessions_accept_all_approved_fuel_and_programme_choices(self):
        result=validate_practice_sessions_v266(choices())
        self.assertEqual(result["session_count"],3)
        self.assertEqual([x["fuel_percent"] for x in result["sessions"]],[10,25,50])
        self.assertEqual(result["private_fields"],["programme","fuel_percent"])
    def test_rejects_bad_session_order_fuel_programme_or_tyre(self):
        for mutate in (
            lambda x:x[0].update(session=2),
            lambda x:x[1].update(fuel_percent=75),
            lambda x:x[2].update(programme="sprint"),
            lambda x:x[0].update(tyre_compound="unknown"),
        ):
            value=choices();mutate(value)
            with self.assertRaises(FreePracticeSessionError):validate_practice_sessions_v266(value)
    def test_public_classification_is_complete_sorted_and_keeps_no_time(self):
        result=build_public_practice_classification_v266(rows(),2)
        self.assertEqual(len(result["classification"]),18)
        self.assertEqual([x["position"] for x in result["classification"]],list(range(1,19)))
        self.assertEqual(result["classification"][-1]["status"],"no_time")
        self.assertTrue(result["complete_classification"])
    def test_public_classification_shows_tyres_but_never_private_choices(self):
        result=build_public_practice_classification_v266(rows(),1)
        for row in result["classification"]:
            self.assertIn(row["tyre_compound"],("soft","medium","hard"))
            self.assertNotIn("programme",row);self.assertNotIn("fuel_percent",row)
    def test_rejects_incomplete_duplicate_or_nonfinite_classification(self):
        with self.assertRaisesRegex(FreePracticeSessionError,"exactly 18"):
            build_public_practice_classification_v266(rows()[:-1],1)
        value=rows();value[-1]["driver_id"]=value[0]["driver_id"]
        with self.assertRaisesRegex(FreePracticeSessionError,"unique"):
            build_public_practice_classification_v266(value,1)
        value=rows();value[0]["elapsed_s"]=float("nan")
        with self.assertRaisesRegex(FreePracticeSessionError,"finite"):
            build_public_practice_classification_v266(value,1)

if __name__=="__main__":unittest.main()
