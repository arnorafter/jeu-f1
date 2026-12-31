import unittest
from imola_cross_source_geometry_v368 import audit_cross_source_v368

class ImolaCrossSourceGeometryTests(unittest.TestCase):
    def fixture(self):
        coords = [[11.0,44.0],[11.001,44.0],[11.001,44.001],[11.0,44.001],[11.0,44.0]]
        nodes = [1,2,3,4,1]
        ways=[]
        for i in range(4):
            ways.append({"way_id":100+i,"node_ids":nodes[i:i+2],
                         "coordinates_lon_lat":coords[i:i+2],
                         "tags":{"oneway":"yes"}})
        osm={
            "relation_id":9291096,
            "member_inventory":[{"type":"node","ref":1,"role":"start"}],
            "main_track_topology":{"components":[{"way_ids":[100,101,102,103],
                "way_count":4,"all_endpoint_degrees_two":True}]},
            "main_track_candidates":ways,
        }
        v361={"tracks":[{"official_gp":"Imola","points":[[0,0],[100,0],[100,100],[0,100],[0,0]]}]}
        return osm,v361

    def test_builds_closed_directed_loop_and_computes_lengths(self):
        osm,v361=self.fixture()
        result=audit_cross_source_v368(osm,v361,((11.0,44.0),(11.001,44.0)))
        self.assertTrue(result["osm_main_track_closed"])
        self.assertEqual(result["osm_main_track_way_count"],4)
        self.assertAlmostEqual(result["lengths_m"]["v361"],400.0,places=3)
        self.assertEqual(result["decision"],"KEEP_V361_GEOMETRY_UNCHANGED_NO_INTERPOLATION")

    def test_rejects_broken_directed_chain(self):
        osm,v361=self.fixture()
        osm["main_track_candidates"][1]["node_ids"]=[20,3]
        with self.assertRaises(ValueError):
            audit_cross_source_v368(osm,v361)

    def test_rejects_non_closed_component(self):
        osm,v361=self.fixture()
        osm["main_track_topology"]["components"][0]["all_endpoint_degrees_two"]=False
        with self.assertRaises(ValueError):
            audit_cross_source_v368(osm,v361)

if __name__ == "__main__":
    unittest.main()
