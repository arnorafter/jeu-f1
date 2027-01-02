import unittest
from types import SimpleNamespace

from V455.live_circuit_visualization_v455 import (
    build_circuit_visual_state_v455,
    load_circuit_visual_track_v455,
)


class LiveCircuitVisualizationV455Tests(unittest.TestCase):
    def test_loads_selected_circuit_centreline_for_visual_display(self):
        track = load_circuit_visual_track_v455("Monza")
        self.assertEqual(track["gp"], "Monza")
        self.assertGreaterEqual(len(track["points"]), 3)
        self.assertTrue(track["visual_only"])
        self.assertGreater(track["circuit_length_m"], 0)

    def test_all_18_calendar_circuits_have_visual_centrelines(self):
        from V396.full_calendar_track_geometry_v396 import OFFICIAL_GPS_V396
        for gp in OFFICIAL_GPS_V396:
            with self.subTest(gp=gp):
                track = load_circuit_visual_track_v455(gp)
                self.assertGreaterEqual(len(track["points"]), 3)
                self.assertTrue(track["visual_only"])

    def test_projects_all_18_cars_with_team_colours(self):
        track = load_circuit_visual_track_v455("Monza")
        rows = tuple(SimpleNamespace(
            car_id=f"car-{i}", driver=f"Driver {i}", team=team,
            position=i + 1, progress_laps=0.1 + i * 0.045,
        ) for i, team in enumerate((
            "Ferrari", "McLaren", "Mercedes", "Force India", "Williams", "Red Bull",
            "Ferrari", "McLaren", "Mercedes", "Force India", "Williams", "Red Bull",
            "Ferrari", "McLaren", "Mercedes", "Force India", "Williams", "Red Bull",
        )))
        visual = build_circuit_visual_state_v455(track, rows)
        self.assertEqual(len(visual["cars"]), 18)
        self.assertEqual(len({car["car_id"] for car in visual["cars"]}), 18)
        self.assertTrue(all(car["team_colour"].startswith("#") for car in visual["cars"]))
        self.assertTrue(all(0 <= car["lap_fraction"] < 1 for car in visual["cars"]))
        self.assertEqual(visual["position_source"],
                         "V101_PROGRESS_LAPS_PROJECTED_ON_V396_CENTRELINE")

    def test_duel_highlight_expires_after_its_published_lap(self):
        from pathlib import Path
        page = Path(__file__).resolve().parents[1] / "V261" / "race.html"
        source = page.read_text(encoding="utf-8")
        self.assertIn("duelCurrent=duel.sample_count&&Number(duel.lap)===Number(p.lap)", source)
        self.assertIn("new Set(duelCurrent?[duel.attacker_id,duel.defender_id]:[])", source)
        self.assertIn('duelCurrent?"⚔️ DUEL EN COURS"', source)

    def test_refuses_duplicate_car_ids_in_full_grid(self):
        track = load_circuit_visual_track_v455("Monza")
        rows = tuple(SimpleNamespace(
            car_id="duplicate" if i < 2 else f"car-{i}",
            driver=f"Driver {i}", team="Ferrari", position=i + 1,
            progress_laps=0.1 + i * 0.01,
        ) for i in range(18))
        with self.assertRaisesRegex(ValueError, "18 unique"):
            build_circuit_visual_state_v455(track, rows)

    def test_refuses_non_finite_live_progress(self):
        track = load_circuit_visual_track_v455("Monza")
        rows = tuple(SimpleNamespace(
            car_id=f"car-{i}", driver=f"Driver {i}", team="Ferrari",
            position=i + 1, progress_laps=float("nan") if i == 0 else i / 20,
        ) for i in range(18))
        with self.assertRaisesRegex(ValueError, "finite"):
            build_circuit_visual_state_v455(track, rows)

    def test_refuses_partial_grid(self):
        track = load_circuit_visual_track_v455("Monza")
        with self.assertRaises(ValueError):
            build_circuit_visual_state_v455(track, ())

    def test_refuses_invalid_circuit_length(self):
        track = load_circuit_visual_track_v455("Monza")
        track["circuit_length_m"] = float("inf")
        with self.assertRaisesRegex(ValueError, "length must be finite and positive"):
            build_circuit_visual_state_v455(track, ())

    def test_refuses_non_monotonic_centreline_distances(self):
        track = load_circuit_visual_track_v455("Monza")
        points = list(track["points"])
        points[1] = {**points[1], "distance_m": points[0]["distance_m"]}
        track["points"] = tuple(points)
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            build_circuit_visual_state_v455(track, ())

    def test_refuses_non_finite_centreline_coordinates(self):
        track = load_circuit_visual_track_v455("Monza")
        points = list(track["points"])
        points[0] = {**points[0], "x_m": float("nan")}
        track["points"] = tuple(points)
        with self.assertRaisesRegex(ValueError, "coordinates must be finite"):
            build_circuit_visual_state_v455(track, ())


if __name__ == "__main__":
    unittest.main()
