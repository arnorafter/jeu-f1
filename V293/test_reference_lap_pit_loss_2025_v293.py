import unittest

from V293.reference_lap_pit_loss_2025_v293 import parse_reference_lap_event_v293


class ReferenceLapPitLossV293Tests(unittest.TestCase):
    def test_subtracts_stationary_per_stop_and_excludes_non_green(self):
        html = """
        <table>
          <tr><th>Lap</th><th>Driver</th><th>Under</th><th>Lane loss</th><th>Pit-lane time</th><th>Stationary</th><th>Counted</th></tr>
          <tr><td>12</td><td>Driver A</td><td>Green</td><td>22.0 s</td><td>23.0 s</td><td>2.5 s</td><td>Yes</td></tr>
          <tr><td>13</td><td>Driver B</td><td>SC</td><td>60.0 s</td><td>23.0 s</td><td>2.4 s</td><td>No: under SC</td></tr>
          <tr><td>14</td><td>Driver C</td><td>Green</td><td>21.0 s</td><td>22.0 s</td><td>—</td><td>Yes</td></tr>
          <tr><td>15</td><td>Driver D</td><td>Green</td><td>24.0 s</td><td>24.0 s</td><td>3.0 s</td><td>Yes</td></tr>
        </table>
        """
        result = parse_reference_lap_event_v293(html, "Canada", 10)
        self.assertEqual(result["counted_green_stop_count"], 3)
        self.assertEqual(result["stationary_available_count"], 2)
        self.assertEqual(result["median_pit_lane_loss_excluding_stationary_s"], 20.25)
        self.assertEqual(result["median_lane_loss_including_stationary_s"], 22.0)

    def test_missing_table_is_explicit_error(self):
        with self.assertRaises(ValueError):
            parse_reference_lap_event_v293("<html><body>no table</body></html>", "Canada", 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
