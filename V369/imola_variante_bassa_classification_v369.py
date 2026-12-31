"""V369 — classify detached Variante Bassa geometry without promoting it to the GP loop."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from typing import Any

EXPECTED_WAYS = {176764793, 1025616646, 1025616647}
EARTH_RADIUS_M = 6_371_008.8

def haversine_m(a: list[float], b: list[float]) -> float:
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlat, dlon = lat2-lat1, lon2-lon1
    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))

def classify_variante_bassa_v369(audit: dict[str, Any]) -> dict[str, Any]:
    components = audit["main_track_topology"]["components"]
    candidates = {int(w["way_id"]): w for w in audit["main_track_candidates"]}
    found = {wid: candidates[wid] for wid in EXPECTED_WAYS if wid in candidates}
    if set(found) != EXPECTED_WAYS:
        raise ValueError(f"Expected three Variante Bassa ways missing from candidates: {sorted(EXPECTED_WAYS-set(found))}")
    detached = [c for c in components if EXPECTED_WAYS.issubset(set(map(int, c["way_ids"])))]
    if len(detached) != 1:
        raise ValueError("The three Variante Bassa ways do not form exactly one connected component")
    other_components = [c for c in components if c is not detached[0]]
    if not other_components:
        raise ValueError("No separate main GP loop component exists")
    main = max(other_components, key=lambda c: c["way_count"])
    if set(map(int, detached[0]["way_ids"])) & set(map(int, main["way_ids"])):
        raise ValueError("Variante Bassa component overlaps the main GP loop")
    rows = []
    total_length = 0.0
    all_coords = []
    for wid in sorted(EXPECTED_WAYS):
        way = found[wid]
        coords = way.get("coordinates_lon_lat", [])
        if len(coords) < 2:
            raise ValueError(f"Way {wid} has insufficient coordinates")
        length = sum(haversine_m(a, b) for a, b in zip(coords, coords[1:]))
        total_length += length
        all_coords.extend(coords)
        rows.append({
            "way_id": wid, "name": way.get("name"), "role": way.get("role"),
            "node_count": len(way.get("node_ids", [])), "length_m": round(length, 2),
            "start_lon_lat": coords[0], "end_lon_lat": coords[-1],
        })
    if any(not row["name"] or "variante bassa" not in row["name"].lower() for row in rows):
        raise ValueError("Every detached way must be explicitly named Variante Bassa")
    return {
        "version": "V369", "relation_id": audit["relation_id"],
        "relation_version": audit.get("relation_version"),
        "classification": "DETACHED_VARIANTE_BASSA_ALTERNATIVE_GEOMETRY_NOT_CURRENT_GP_LOOP",
        "confidence": "HIGH_FOR_SEPARATION_AND_LABEL; DATE_OR_EXACT_HISTORICAL_CONFIGURATION_UNRESOLVED",
        "ways": rows, "component_way_count": detached[0]["way_count"],
        "component_endpoint_degrees": detached[0]["endpoint_degrees"],
        "total_length_m": round(total_length, 2),
        "bbox_lon_lat": {
            "west": min(p[0] for p in all_coords), "south": min(p[1] for p in all_coords),
            "east": max(p[0] for p in all_coords), "north": max(p[1] for p in all_coords),
        },
        "official_history": {
            "1972": "Autodromo Imola's official history says the Variante Bassa was built to slow cars on the pit straight.",
            "2009": "The official circuit history says a Nuova Variante Bassa was built to neutralize the slight right-hand bend used by cars.",
            "current_reference": "The 2024 FIA circuit map defines the active GP centreline as 4.909 km.",
        },
        "decision": "KEEP_OUT_OF_CURRENT_GP_CENTERLINE; PRESERVE_AS_SEPARATE_VARIANT",
        "unresolved": [
            "The exact historical configuration represented by these three OSM ways is not dated by relation topology alone.",
            "Do not replace, append, or interpolate these ways into V361 or the current GP route.",
            "A later georeferenced overlay against dated official/historic circuit plans is required before assigning a specific pre-2009 or post-2009 layout.",
        ],
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True, help="V367 relation audit JSON")
    parser.add_argument("--output", type=Path, default=Path("V369/imola_variante_bassa_v369.json"))
    args = parser.parse_args()
    result = classify_variante_bassa_v369(json.loads(args.input.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
