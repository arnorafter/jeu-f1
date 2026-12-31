import unittest
from imola_variante_bassa_classification_v369 import classify_variante_bassa_v369

def way(wid, name, coords):
    return {"way_id":wid,"name":name,"role":"","node_ids":list(range(len(coords))),"coordinates_lon_lat":coords}

class V369Tests(unittest.TestCase):
    def fixture(self):
        ids=[176764793,1025616646,1025616647]
        coords=[[[11.7,44.34],[11.701,44.341]],[[11.701,44.341],[11.702,44.342]],[[11.702,44.342],[11.703,44.343]]]
        return {
            "relation_id":9291096,"relation_version":6,
            "main_track_candidates":[way(i,"Variante Bassa",c) for i,c in zip(ids,coords)] +
                [way(500,"GP loop",[[11.71,44.34],[11.72,44.34]])],
            "main_track_topology":{"components":[
                {"way_ids":ids,"way_count":3,"endpoint_degrees":{"1":2,"2":2,"3":2,"4":2}},
                {"way_ids":[500],"way_count":1,"endpoint_degrees":{"10":1,"11":1}}
            ]}
        }

    def test_detached_variant_is_preserved_separately(self):
        result=classify_variante_bassa_v369(self.fixture())
        self.assertEqual(result["classification"],"DETACHED_VARIANTE_BASSA_ALTERNATIVE_GEOMETRY_NOT_CURRENT_GP_LOOP")
        self.assertEqual(result["component_way_count"],3)
        self.assertEqual(len(result["ways"]),3)
        self.assertIn("KEEP_OUT_OF_CURRENT_GP_CENTERLINE",result["decision"])

    def test_missing_way_fails_closed(self):
        data=self.fixture()
        data["main_track_candidates"]=data["main_track_candidates"][:-1]
        data["main_track_candidates"].pop(0)
        with self.assertRaises(ValueError):
            classify_variante_bassa_v369(data)

    def test_connected_to_main_loop_fails_closed(self):
        data=self.fixture()
        data["main_track_topology"]["components"][0]["way_ids"].append(500)
        with self.assertRaises(ValueError):
            classify_variante_bassa_v369(data)

    def test_wrong_name_fails_closed(self):
        data=self.fixture()
        data["main_track_candidates"][0]["name"]="Access road"
        with self.assertRaises(ValueError):
            classify_variante_bassa_v369(data)

if __name__=="__main__":
    unittest.main()
