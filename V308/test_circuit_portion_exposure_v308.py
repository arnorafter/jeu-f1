import unittest
from V308.circuit_portion_exposure_v308 import PORTION_COUNTS_V308, validate_portion_counts_v308

class TestPortionExposureV308(unittest.TestCase):
    def test_exact_18_championship_circuits(self):
        self.assertEqual(len(PORTION_COUNTS_V308), 18)
        self.assertNotIn("Monaco historique (optionnel)", PORTION_COUNTS_V308)

    def test_portion_counts_are_positive_and_complete(self):
        for circuit, counts in PORTION_COUNTS_V308.items():
            self.assertTrue(counts, circuit)
            self.assertGreaterEqual(sum(counts.values()), 8)
            self.assertLessEqual(sum(counts.values()), 14)
            self.assertTrue(all(isinstance(v, int) and v >= 0 for v in counts.values()))

    def test_validation(self):
        validate_portion_counts_v308()

if __name__ == "__main__":
    unittest.main()
