import unittest
from imola_osm_source_audit_v366 import audit_osm_candidate_v366

class ImolaOsmSourceAuditTests(unittest.TestCase):
    def candidate(self, **overrides):
        value = {"osm_type":"way","osm_id":59374219,"name":"Tribuna A",
                 "tags":{"building":"grandstand","leisure":"bleachers"},
                 "source_url":"https://www.openstreetmap.org/way/59374219"}
        value.update(overrides)
        return value

    def test_rejects_grandstand_misidentified_as_circuit_geometry(self):
        self.assertEqual(audit_osm_candidate_v366(self.candidate())["status"],
                         "REJECTED_NOT_TRACK_GEOMETRY")

    def test_raceway_way_is_only_a_candidate_until_geometry_review(self):
        result = audit_osm_candidate_v366(self.candidate(
            osm_id=196368195, name="Pit Lane", tags={"highway":"raceway"}))
        self.assertEqual(result["status"], "RACEWAY_WAY_REQUIRES_GEOMETRY_REVIEW")

    def test_circuit_relation_requires_member_extraction(self):
        result = audit_osm_candidate_v366(self.candidate(
            osm_type="relation", osm_id=9291096,
            name="Autodromo Internazionale Enzo e Dino Ferrari",
            tags={"type":"circuit"},
            source_url="https://www.openstreetmap.org/relation/9291096"))
        self.assertEqual(result["status"], "CIRCUIT_RELATION_REQUIRES_MEMBER_EXTRACTION")

    def test_rejects_missing_provenance(self):
        with self.assertRaises(ValueError):
            audit_osm_candidate_v366({"osm_type":"way"})

    def test_rejects_invalid_osm_id(self):
        with self.assertRaises(ValueError):
            audit_osm_candidate_v366(self.candidate(osm_id=0))

if __name__ == "__main__":
    unittest.main()
