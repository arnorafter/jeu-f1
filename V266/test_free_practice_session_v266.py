import unittest, json, threading
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from V111 import f1_web_service_v111 as service
from V266.free_practice_session_v266 import (
    FreePracticeSessionError, validate_practice_sessions_v266,
    build_public_practice_classification_v266,
)

def choices():
    return [{"session":i,"programme":"race" if i%2 else "qualifying","technical_program":("aerodynamics","mechanical_grip","braking")[i-1],
             "fuel_percent":(10,25,50,100)[i-1],"tyre_compound":("soft","medium","hard")[i-1]}
            for i in range(1,4)]

def rows():
    return [{"driver_id":f"D{i:02d}","driver":f"Driver {i:02d}","team":f"Team {i//3}",
             "tyre_compound":("soft","medium","hard")[i%3],
             "elapsed_s":None if i==17 else 90.0+i/100,
             "last_lap_s":None if i==17 else 90.1+i/100,
             "programme":"qualifying","fuel_percent":10} for i in range(18)]

class FreePracticeSessionV266Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),service.F1Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=2)
    def test_api_accepts_session_choices_and_classification(self):
        payload={"schema_version":1,"sessions":choices()}
        req=Request(self.base+"/api/new-game/free-practice/session",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req) as response: data=json.load(response)
        self.assertEqual(data["version"],"V266");self.assertEqual(data["session_count"],3)
        payload={"schema_version":1,"session":1,"rows":rows()}
        req=Request(self.base+"/api/new-game/free-practice/classification",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req) as response: data=json.load(response)
        self.assertEqual(len(data["classification"]),18)
        self.assertNotIn("fuel_percent",data["classification"][0])
    def test_api_rejects_bad_fuel(self):
        value=choices();value[0]["fuel_percent"]=80
        req=Request(self.base+"/api/new-game/free-practice/session",data=json.dumps({"schema_version":1,"sessions":value}).encode(),headers={"Content-Type":"application/json"})
        from urllib.error import HTTPError
        with self.assertRaises(HTTPError) as caught:urlopen(req)
        self.assertEqual(caught.exception.code,400)
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),service.F1Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=2)
    def test_api_accepts_session_choices_and_classification(self):
        payload={"schema_version":1,"sessions":choices()}
        req=Request(self.base+"/api/new-game/free-practice/session",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req) as response: data=json.load(response)
        self.assertEqual(data["version"],"V266");self.assertEqual(data["session_count"],3)
        payload={"schema_version":1,"session":1,"rows":rows()}
        req=Request(self.base+"/api/new-game/free-practice/classification",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req) as response: data=json.load(response)
        self.assertEqual(len(data["classification"]),18)
        self.assertNotIn("fuel_percent",data["classification"][0])
    def test_api_rejects_bad_fuel(self):
        value=choices();value[0]["fuel_percent"]=80
        req=Request(self.base+"/api/new-game/free-practice/session",data=json.dumps({"schema_version":1,"sessions":value}).encode(),headers={"Content-Type":"application/json"})
        from urllib.error import HTTPError
        with self.assertRaises(HTTPError) as caught:urlopen(req)
        self.assertEqual(caught.exception.code,400)
    def test_three_sessions_accept_all_approved_fuel_and_programme_choices(self):
        result=validate_practice_sessions_v266(choices())
        self.assertEqual(result["session_count"],3)
        self.assertEqual([x["fuel_percent"] for x in result["sessions"]],[10,25,50])
        self.assertEqual(result["private_fields"],["programme","technical_program","fuel_percent"])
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
        self.assertEqual(result["classification"][0]["gap_to_leader_s"],0.0)
        self.assertIsNone(result["classification"][-1]["gap_to_leader_s"])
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
