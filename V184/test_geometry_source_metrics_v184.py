import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "Hockenheim.csv": (914, 4569.201524361226, 4569.2),
    "Nuerburgring.csv": (1029, 5144.105477352725, 5144.1),
}

def closed_length(points):
    return sum(math.hypot(points[(i + 1) % len(points)][0] - points[i][0],
                          points[(i + 1) % len(points)][1] - points[i][1])
               for i in range(len(points)))

def read_points(path):
    points = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.reader(line for line in f if not line.startswith("#")):
            if row:
                points.append((float(row[0]), float(row[1])))
    return points

def test_tumftm_historical_geometry_matches_workbook_lengths():
    for filename, (expected_count, expected_length, workbook_length) in EXPECTED.items():
        points = read_points(ROOT / "geometry_sources" / filename)
        assert len(points) == expected_count
        measured = closed_length(points)
        assert abs(measured - expected_length) < 0.01
        assert abs(measured - workbook_length) / workbook_length < 0.0001

def test_rejected_tumftm_layouts_are_not_marked_as_accepted():
    import json
    manifest = json.loads((ROOT / "geometry_source_manifest.json").read_text(encoding="utf-8"))
    by_name = {item["circuit"]: item for item in manifest["candidates"]}
    assert by_name["Abu Dhabi"]["status"] == "REJECT_PRE_2021_LAYOUT"
    assert by_name["Zandvoort"]["status"] == "REJECT_LAYOUT_NOT_MATCHING_CURRENT_F1_CONFIGURATION"
    assert by_name["Imola"]["status"] == "NO_TUMFTM_FILE_FOUND"
