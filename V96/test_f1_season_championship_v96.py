import unittest
from types import SimpleNamespace
from f1_season_championship_v96 import build_season_championship_v96


def classified(gp, points):
    rows = []
    for i in range(18):
        team = "Ferrari" if i < 2 else ("McLaren" if i < 4 else f"Team{i}")
        rows.append(SimpleNamespace(
            position=i+1, car_id=f"{gp}-CAR-{i+1}", driver=f"Driver {i+1}",
            team=team, points=float(points[i]), elapsed_s=1000.0+i,
            tied_positions=(i+1,),
        ))
    return SimpleNamespace(classification=tuple(rows))


class V96SeasonChampionshipTests(unittest.TestCase):
    def test_accumulates_driver_and_team_points_across_rounds(self):
        a = [10, 6] + [0]*16
        b = [6, 10] + [0]*16
        out = build_season_championship_v96((("GP 1", classified("A", a)),
                                             ("GP 2", classified("B", b))))
        self.assertEqual(out.completed_grands_prix, 2)
        self.assertEqual(out.drivers[0].points, 16.0)
        ferrari = next(x for x in out.teams if x.team == "Ferrari")
        self.assertEqual(ferrari.points, 32.0)
        self.assertEqual(ferrari.race_starts, 4)

    def test_equal_points_share_rank_without_invented_tiebreak(self):
        p = [10, 6] + [0]*16
        out = build_season_championship_v96((("GP", classified("A", p)),))
        leaders = [x for x in out.drivers if x.points == 10.0]
        self.assertEqual(len(leaders), 1)
        # A symmetric second round makes the first two drivers equal.
        q = [6, 10] + [0]*16
        out = build_season_championship_v96((("GP1", classified("A", p)),
                                             ("GP2", classified("B", q))))
        leaders = [x for x in out.drivers if x.points == 16.0]
        self.assertEqual(len(leaders), 2)
        self.assertEqual({x.rank for x in leaders}, {1})

    def test_rejects_duplicate_grand_prix(self):
        p = [10, 6] + [0]*16
        with self.assertRaisesRegex(ValueError, "duplicate Grand Prix"):
            build_season_championship_v96((("Monza", classified("A", p)),
                                           ("Monza", classified("B", p))))

    def test_rejects_driver_switching_teams(self):
        p = [10, 6] + [0]*16
        first = classified("A", p)
        second = classified("B", p)
        rows = list(second.classification)
        rows[0] = SimpleNamespace(**{**vars(rows[0]), "team": "McLaren"})
        second = SimpleNamespace(classification=tuple(rows))
        with self.assertRaisesRegex(ValueError, "multiple teams"):
            build_season_championship_v96((("GP1", first), ("GP2", second)))

    def test_rejects_incomplete_grid(self):
        p = [10, 6] + [0]*16
        bad = SimpleNamespace(classification=classified("A", p).classification[:-1])
        with self.assertRaisesRegex(ValueError, "18 unique"):
            build_season_championship_v96((("GP", bad),))


if __name__ == "__main__":
    unittest.main()
