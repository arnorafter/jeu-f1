"""Download georeferenced WMS 1.1.1 PNG tiles for the Imola orthophoto audit.

Uses only the Python standard library. The caller must supply the exact WMS layer
name discovered from GetCapabilities and a WGS84 bbox (west,south,east,north).
Each tile is saved with a PNG world file; no image resampling or edge tracing is
performed here.
"""
from __future__ import annotations
import argparse
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import xml.etree.ElementTree as ET

DEFAULT_WMS = "https://servizigis.regione.emilia-romagna.it/wms/rer2022_rgb"


def get_capabilities(url: str = DEFAULT_WMS, timeout: int = 30) -> list[dict]:
    query = urlencode({"service": "WMS", "version": "1.1.1", "request": "GetCapabilities"})
    with urlopen(url + ("&" if "?" in url else "?") + query, timeout=timeout) as response:
        root = ET.fromstring(response.read())
    layers = []
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] == "Layer":
            name = next((c.text for c in node if c.tag.rsplit("}", 1)[-1] == "Name" and c.text), None)
            title = next((c.text for c in node if c.tag.rsplit("}", 1)[-1] == "Title" and c.text), None)
            if name:
                layers.append({"name": name, "title": title or name})
    return layers


def tile_bounds(bbox: tuple[float, float, float, float], columns: int, rows: int):
    west, south, east, north = bbox
    if not (west < east and south < north and columns > 0 and rows > 0):
        raise ValueError("Invalid bbox or tile grid")
    dx, dy = (east - west) / columns, (north - south) / rows
    for row in range(rows):
        for col in range(columns):
            yield row, col, (west + col * dx, south + row * dy,
                             west + (col + 1) * dx, south + (row + 1) * dy)


def get_map_url(base: str, layer: str, bounds, width: int, height: int) -> str:
    west, south, east, north = bounds
    params = urlencode({
        "service": "WMS", "version": "1.1.1", "request": "GetMap",
        "layers": layer, "styles": "", "srs": "EPSG:4326",
        "bbox": f"{west:.9f},{south:.9f},{east:.9f},{north:.9f}",
        "width": width, "height": height, "format": "image/png",
        "transparent": "false",
    })
    return base + ("&" if "?" in base else "?") + params


def download_tiles(base: str, layer: str, bbox, out: Path, columns=4, rows=4,
                   width=1024, height=1024, timeout=45):
    out.mkdir(parents=True, exist_ok=True)
    saved = []
    for row, col, bounds in tile_bounds(tuple(bbox), columns, rows):
        url = get_map_url(base, layer, bounds, width, height)
        with urlopen(url, timeout=timeout) as response:
            data = response.read()
            content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/png") or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise RuntimeError(f"WMS returned non-PNG response for tile {row},{col}: {content_type}")
        path = out / f"imola_rer2022_r{row:02d}_c{col:02d}.png"
        path.write_bytes(data)
        west, south, east, north = bounds
        # WGS84 lon/lat pixel centres; world-file order A,D,B,E,C,F.
        a, e = (east - west) / width, -(north - south) / height
        c, f = west + a / 2, north + e / 2
        path.with_suffix(".pgw").write_text(
            f"{a:.12f}\n0.0\n0.0\n{e:.12f}\n{c:.12f}\n{f:.12f}\n",
            encoding="ascii")
        saved.append(path.name)
    return saved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capabilities", action="store_true")
    parser.add_argument("--url", default=DEFAULT_WMS)
    parser.add_argument("--layer")
    parser.add_argument("--bbox", nargs=4, type=float, metavar=("WEST", "SOUTH", "EAST", "NORTH"))
    parser.add_argument("--out", type=Path, default=Path("imola_orthophoto_tiles"))
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--rows", type=int, default=4)
    parser.add_argument("--size", type=int, default=1024)
    args = parser.parse_args()
    if args.capabilities:
        for item in get_capabilities(args.url):
            print(f"{item['name']}\t{item['title']}")
        return
    if not args.layer or not args.bbox:
        parser.error("--layer and --bbox are required unless --capabilities is used")
    files = download_tiles(args.url, args.layer, args.bbox, args.out,
                           args.columns, args.rows, args.size, args.size)
    print(f"Downloaded {len(files)} tiles to {args.out}")


if __name__ == "__main__":
    main()
