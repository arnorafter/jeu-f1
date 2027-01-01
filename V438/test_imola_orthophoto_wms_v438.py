import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from V438.imola_orthophoto_wms_v438 import tile_bounds, get_map_url, download_tiles

PNG = b"\x89PNG\r\n\x1a\n" + b"test"


class FakeResponse:
    headers = {"Content-Type": "image/png"}
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return PNG


class ImolaWmsAcquisitionTests(unittest.TestCase):
    def test_grid_covers_bbox_without_gaps_or_overlap(self):
        tiles = list(tile_bounds((11.7, 44.3, 11.8, 44.4), 2, 2))
        self.assertEqual(len(tiles), 4)
        for actual, expected in zip(tiles[0][2], (11.7, 44.3, 11.75, 44.35)):
            self.assertAlmostEqual(actual, expected, places=10)
        for actual, expected in zip(tiles[-1][2], (11.75, 44.35, 11.8, 44.4)):
            self.assertAlmostEqual(actual, expected, places=10)

    def test_rejects_invalid_bbox(self):
        with self.assertRaises(ValueError):
            list(tile_bounds((1, 2, 1, 3), 1, 1))

    def test_wms_uses_axis_safe_111_lon_lat_bbox(self):
        url = get_map_url("https://example.test/wms", "ortho_rgb",
                          (11.7, 44.3, 11.8, 44.4), 512, 512)
        self.assertIn("version=1.1.1", url)
        self.assertIn("srs=EPSG%3A4326", url)
        self.assertIn("bbox=11.700000000%2C44.300000000%2C11.800000000%2C44.400000000", url)

    def test_download_writes_png_and_world_file(self):
        with tempfile.TemporaryDirectory() as tmp, patch(
                "V438.imola_orthophoto_wms_v438.urlopen", return_value=FakeResponse()) as get:
            saved = download_tiles("https://example.test/wms", "ortho_rgb",
                                   (11.7, 44.3, 11.8, 44.4), Path(tmp),
                                   columns=1, rows=1, width=100, height=100)
            self.assertEqual(len(saved), 1)
            png = Path(tmp) / saved[0]
            self.assertEqual(png.read_bytes(), PNG)
            world = png.with_suffix(".pgw").read_text().splitlines()
            self.assertEqual(len(world), 6)
            self.assertAlmostEqual(float(world[0]), 0.001)
            self.assertAlmostEqual(float(world[3]), -0.001)
            get.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
