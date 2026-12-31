import unittest
from imola_relation_extract_v367 import audit_relation_v367

class ImolaRelationExtractionTests(unittest.TestCase):
    def fixture(self):
        return {"elements":[
            {"type":"relation","id":9291096,"version":6,"timestamp":"2026-12-01T00:00:00Z",
             "tags":{"type":"circuit","name":"Autodromo Internazionale Enzo e Dino Ferrari"},
             "members":[
                 {"type":"way","ref":10,"role":""},
                 {"type":"way","ref":11,"role":"pit_lane"},
                 {"type":"node","ref":99,"role":"start"},
             ]},
            {"type":"way","id":10,"nodes":[1,2,3],"tags":{"highway":"raceway","name":"Main track"}},
            {"type":"way","id":11,"nodes":[4,5],"tags":{"highway":"raceway","name":"Pit Lane"}},
            {"type":"node","id":1,"lat":44.0,"lon":11.0},
            {"type":"node","id":2,"lat":44.1,"lon":11.1},
            {"type":"node","id":3,"lat":44.2,"lon":11.2},
            {"type":"node","id":4,"lat":44.3,"lon":11.3},
            {"type":"node","id":5,"lat":44.4,"lon":11.4},
        ]}

    def test_separates_main_track_from_pit_lane(self):
        result = audit_relation_v367(self.fixture())
        self.assertEqual([w["way_id"] for w in result["main_track_candidates"]], [10])
        self.assertEqual([w["way_id"] for w in result["pit_lane_candidates"]], [11])

    def test_preserves_relation_member_order_and_roles(self):
        result = audit_relation_v367(self.fixture())
        self.assertEqual([m["index"] for m in result["member_inventory"]], [0,1,2])
        self.assertEqual(result["member_inventory"][1]["role"], "pit_lane")

    def test_preserves_way_node_order_and_coordinates(self):
        result = audit_relation_v367(self.fixture())
        way = result["main_track_candidates"][0]
        self.assertEqual(way["node_ids"], [1,2,3])
        self.assertEqual(way["coordinates_lon_lat"], [[11.0,44.0],[11.1,44.1],[11.2,44.2]])

    def test_detects_missing_main_track_candidate(self):
        data = self.fixture()
        data["elements"] = [e for e in data["elements"] if e.get("id") != 10]
        result = audit_relation_v367(data)
        self.assertEqual(result["decision"], "NO_MAIN_TRACK_CENTERLINE_MEMBER_TAGGED_HIGHWAY_RACEWAY")

    def test_requires_target_relation(self):
        with self.assertRaises(ValueError):
            audit_relation_v367({"elements":[]})

if __name__ == "__main__":
    unittest.main()
