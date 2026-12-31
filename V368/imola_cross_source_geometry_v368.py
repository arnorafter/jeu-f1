"""V368 — cross-source geometry comparison for Imola (OSM vs V361)."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from typing import Any
from pyproj import Transformer
from imola_relation_extract_v367 import audit_relation_v367, fetch_relation_full

FIA_REFERENCE_LENGTH_M = 4909.0
V361_SEGMENT_ENDPOINTS_WGS84 = (
    (11.711708, 44.340724),
    (11.717065, 44.340749),
)

def _heading(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

def _heading_delta(a: float, b: float) -> float:
    return abs((b - a + 180.0) % 360.0 - 180.0)

def _assemble_directed_loop(osm_audit: dict[str, Any]) -> tuple[list[tuple[float,float]], list[int], list[int]]:
    components = osm_audit["main_track_topology"]["components"]
    component = max(components, key=lambda item: item["way_count"])
    if not component["all_endpoint_degrees_two"]:
        raise ValueError("largest raceway component is not a closed degree-2 loop")
    way_ids = set(component["way_ids"])
    ways = {int(w["way_id"]): w for w in osm_audit["main_track_candidates"] if int(w["way_id"]) in way_ids}
    if set(ways) != way_ids:
        raise ValueError("component references a way without extracted geometry")
    starts = [int(m["ref"]) for m in osm_audit["member_inventory"]
              if m["type"] == "node" and m["role"] == "start"]
    if len(starts) != 1:
        raise ValueError("relation must contain exactly one start node")
    start = starts[0]
    current = start
    used: set[int] = set()
    coordinates: list[tuple[float,float]] = []
    node_ids = [start]
    ordered_way_ids: list[int] = []
    while len(used) < len(ways):
        outgoing = [
            (wid, way) for wid, way in ways.items()
            if wid not in used and way["node_ids"] and int(way["node_ids"][0]) == current
        ]
        if len(outgoing) != 1:
            raise ValueError(f"directed route is ambiguous or broken at node {current}: {len(outgoing)} outgoing ways")
        wid, way = outgoing[0]
        if way.get("tags", {}).get("oneway") != "yes":
            raise ValueError(f"way {wid} lacks the expected oneway=yes direction tag")
        nodes = [int(n) for n in way["node_ids"]]
        coords = [(float(p[0]), float(p[1])) for p in way["coordinates_lon_lat"]]
        if len(nodes) != len(coords) or len(nodes) < 2:
            raise ValueError(f"way {wid} has inconsistent node/coordinate arrays")
        if nodes[0] != current:
            raise ValueError(f"way {wid} does not begin at current route node")
        coordinates.extend(coords if not coordinates else coords[1:])
        node_ids.extend(nodes[1:])
        current = nodes[-1]
        used.add(wid)
        ordered_way_ids.append(wid)
    if current != start:
        raise ValueError("directed main-track path does not close at its start node")
    if len(used) != len(way_ids):
        raise ValueError("not all ways in the main closed component were consumed")
    return coordinates, node_ids, ordered_way_ids

def audit_cross_source_v368(
    osm_audit: dict[str, Any],
    v361_document: dict[str, Any],
    v361_segment_endpoints_wgs84: tuple[tuple[float,float], tuple[float,float]] = V361_SEGMENT_ENDPOINTS_WGS84,
) -> dict[str, Any]:
    track = next((t for t in v361_document["tracks"] if t["official_gp"] == "Imola"), None)
    if track is None:
        raise ValueError("V361 document does not contain Imola")
    v361_points = track.get("points", [])
    if len(v361_points) < 4:
        raise ValueError("V361 Imola geometry has insufficient points")
    v361_lengths = [math.dist(a, b) for a, b in zip(v361_points, v361_points[1:])]
    v361_max_index = max(range(len(v361_lengths)), key=v361_lengths.__getitem__)

    osm_coords, osm_nodes, way_order = _assemble_directed_loop(osm_audit)
    project = Transformer.from_crs("EPSG:4326", "EPSG:32632", always_xy=True)
    osm_xy = [project.transform(lon, lat) for lon, lat in osm_coords]
    osm_lengths = [math.dist(a, b) for a, b in zip(osm_xy, osm_xy[1:])]
    osm_max_index = max(range(len(osm_lengths)), key=osm_lengths.__getitem__)
    if osm_max_index == 0 or osm_max_index + 2 >= len(osm_xy):
        raise ValueError("longest OSM segment lacks adjacent heading context")
    h_prev = _heading(osm_xy[osm_max_index - 1], osm_xy[osm_max_index])
    h_seg = _heading(osm_xy[osm_max_index], osm_xy[osm_max_index + 1])
    h_next = _heading(osm_xy[osm_max_index + 1], osm_xy[osm_max_index + 2])
    expected_xy = [project.transform(*p) for p in v361_segment_endpoints_wgs84]
    nearest = []
    for expected in expected_xy:
        nearest.append(min(math.dist(expected, point) for point in osm_xy))
    v361_total = sum(v361_lengths)
    osm_total = sum(osm_lengths)
    endpoint_match = max(nearest) <= 5.0
    aligned = _heading_delta(h_prev, h_seg) <= 6.0 and _heading_delta(h_seg, h_next) <= 6.0
    return {
        "official_gp": "Imola",
        "osm_relation_id": osm_audit["relation_id"],
        "osm_relation_version": osm_audit.get("relation_version"),
        "osm_main_track_way_count": len(way_order),
        "osm_main_track_node_count": len(osm_coords),
        "osm_main_track_closed": osm_nodes[0] == osm_nodes[-1],
        "osm_ordered_way_ids_from_start": way_order,
        "lengths_m": {
            "fia_official_reference": FIA_REFERENCE_LENGTH_M,
            "v361": round(v361_total, 3),
            "osm": round(osm_total, 3),
            "v361_minus_fia": round(v361_total - FIA_REFERENCE_LENGTH_M, 3),
            "osm_minus_fia": round(osm_total - FIA_REFERENCE_LENGTH_M, 3),
            "v361_relative_error_percent": round((v361_total / FIA_REFERENCE_LENGTH_M - 1) * 100, 4),
            "osm_relative_error_percent": round((osm_total / FIA_REFERENCE_LENGTH_M - 1) * 100, 4),
        },
        "v361_longest_segment": {
            "index": v361_max_index,
            "length_m": round(v361_lengths[v361_max_index], 3),
            "start_xy_local_m": v361_points[v361_max_index],
            "end_xy_local_m": v361_points[v361_max_index + 1],
            "source_wgs84_endpoints": [list(p) for p in v361_segment_endpoints_wgs84],
        },
        "osm_longest_segment": {
            "index_from_start": osm_max_index,
            "length_m": round(osm_lengths[osm_max_index], 3),
            "start_node_id": osm_nodes[osm_max_index],
            "end_node_id": osm_nodes[osm_max_index + 1],
            "start_lon_lat": list(osm_coords[osm_max_index]),
            "end_lon_lat": list(osm_coords[osm_max_index + 1]),
            "previous_segment_m": round(osm_lengths[osm_max_index - 1], 3),
            "next_segment_m": round(osm_lengths[osm_max_index + 1], 3),
            "entry_heading_delta_deg": round(_heading_delta(h_prev, h_seg), 3),
            "exit_heading_delta_deg": round(_heading_delta(h_seg, h_next), 3),
        },
        "nearest_osm_distance_to_v361_segment_endpoints_m": [round(x, 3) for x in nearest],
        "interpretation": (
            "STRONG_CROSS_SOURCE_SUPPORT_FOR_LONG_STRAIGHT_OR_GENTLE_CURVE; "
            "MIDSEGMENT_CURVATURE_NOT_CERTIFIED"
            if endpoint_match and aligned else
            "CROSS_SOURCE_ALIGNMENT_INCONCLUSIVE"
        ),
        "decision": "KEEP_V361_GEOMETRY_UNCHANGED_NO_INTERPOLATION",
        "limitations": [
            "The two sources independently encode a long chord at the same location, but neither samples the interior of that chord.",
            "The heading changes are measured at the chord boundaries only; they do not prove zero curvature inside it.",
            "The OSM source is a distinct mapped dataset, but its source tags reference official circuit documentation; full upstream provenance independence is not asserted.",
        ],
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v361", type=Path, default=Path("V361/expanded_missing_circuit_centerlines_v361.json"))
    parser.add_argument("--osm-audit", type=Path, help="Reuse a V367 extraction to avoid a second live Overpass request")
    parser.add_argument("--output", type=Path, default=Path("V368/imola_cross_source_audit_v368.json"))
    args = parser.parse_args()
    if args.osm_audit:
        osm_audit = json.loads(args.osm_audit.read_text())
    else:
        osm_raw = fetch_relation_full()
        osm_audit = audit_relation_v367(osm_raw)
    v361_doc = json.loads(args.v361.read_text())
    result = audit_cross_source_v368(osm_audit, v361_doc)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
