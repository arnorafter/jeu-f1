"""V367 — reproducible extraction and topology audit of OSM Imola relation 9291096.

No centerline is accepted merely because a way is tagged highway=raceway.
The report preserves member roles, way node order and coordinates. Pit-lane
members are explicitly excluded from the main-course candidate set.
"""
from __future__ import annotations
import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

RELATION_ID = 9291096
OVERPASS_ENDPOINTS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)

def fetch_relation_full(relation_id: int = RELATION_ID, timeout: int = 90) -> dict[str, Any]:
    query = f"[out:json][timeout:60];relation({relation_id});out meta;>;out body;"
    payload = urllib.parse.urlencode({"data": query}).encode()
    errors = []
    for endpoint in OVERPASS_ENDPOINTS:
        request = urllib.request.Request(
            endpoint, data=payload, headers={"User-Agent": "F1GameGeometryAudit/1.0 (research; contact via repository)"}
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            if not isinstance(data.get("elements"), list):
                raise ValueError("Overpass response has no elements array")
            return data
        except (OSError, urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{endpoint}: {type(exc).__name__}: {exc}")
            time.sleep(1)
    raise RuntimeError("All Overpass endpoints failed: " + " | ".join(errors))

def _components(ways: list[dict[str, Any]]) -> dict[str, Any]:
    by_id = {int(w["id"]): w for w in ways}
    node_to_ways: dict[int, list[int]] = defaultdict(list)
    for way in ways:
        nodes = way.get("nodes", [])
        if len(nodes) >= 2:
            node_to_ways[int(nodes[0])].append(int(way["id"]))
            node_to_ways[int(nodes[-1])].append(int(way["id"]))
    unseen = set(by_id)
    components = []
    while unseen:
        seed = min(unseen)
        queue = deque([seed])
        found = set()
        while queue:
            wid = queue.popleft()
            if wid in found:
                continue
            found.add(wid)
            unseen.discard(wid)
            way = by_id[wid]
            nodes = way.get("nodes", [])
            if len(nodes) >= 2:
                for nid in (int(nodes[0]), int(nodes[-1])):
                    queue.extend(x for x in node_to_ways[nid] if x not in found)
        endpoints = defaultdict(int)
        for wid in found:
            nodes = by_id[wid].get("nodes", [])
            if len(nodes) >= 2:
                endpoints[int(nodes[0])] += 1
                endpoints[int(nodes[-1])] += 1
        components.append({
            "way_ids": sorted(found),
            "way_count": len(found),
            "endpoint_degrees": {str(k): v for k, v in sorted(endpoints.items())},
            "all_endpoint_degrees_two": bool(endpoints) and all(v == 2 for v in endpoints.values()),
        })
    return {"component_count": len(components), "components": components}

def audit_relation_v367(data: dict[str, Any]) -> dict[str, Any]:
    elements = data.get("elements")
    if not isinstance(elements, list):
        raise ValueError("elements must be a list")
    relation = next((e for e in elements if e.get("type") == "relation" and e.get("id") == RELATION_ID), None)
    if relation is None:
        raise ValueError(f"relation {RELATION_ID} absent from payload")
    ways_by_id = {int(e["id"]): e for e in elements if e.get("type") == "way"}
    nodes_by_id = {int(e["id"]): e for e in elements if e.get("type") == "node"}
    members = relation.get("members", [])
    member_rows = []
    main_candidates = []
    pit_candidates = []
    unresolved_raceway = []
    for index, member in enumerate(members):
        row = {
            "index": index,
            "type": member.get("type"),
            "ref": member.get("ref"),
            "role": member.get("role", ""),
        }
        if member.get("type") == "way":
            way = ways_by_id.get(int(member["ref"]))
            if way:
                tags = way.get("tags", {})
                row.update({"name": tags.get("name"), "highway": tags.get("highway"),
                            "nodes_count": len(way.get("nodes", []))})
                if tags.get("highway") == "raceway":
                    if member.get("role") == "pit_lane":
                        pit_candidates.append(way)
                    else:
                        main_candidates.append(way)
                elif member.get("role") not in {"", "pit_lane"}:
                    unresolved_raceway.append(row)
            else:
                row["missing_geometry"] = True
        member_rows.append(row)

    node_rows = {
        str(nid): {"lat": node.get("lat"), "lon": node.get("lon")}
        for nid, node in nodes_by_id.items()
    }
    candidate_rows = []
    for way in main_candidates + pit_candidates:
        candidate_rows.append({
            "way_id": int(way["id"]),
            "name": way.get("tags", {}).get("name"),
            "role": next((m.get("role", "") for m in members
                          if m.get("type") == "way" and int(m.get("ref", -1)) == int(way["id"])), ""),
            "tags": way.get("tags", {}),
            "node_ids": way.get("nodes", []),
            "coordinates_lon_lat": [
                [nodes_by_id[nid]["lon"], nodes_by_id[nid]["lat"]]
                for nid in way.get("nodes", []) if nid in nodes_by_id
            ],
        })
    return {
        "relation_id": RELATION_ID,
        "relation_version": relation.get("version"),
        "relation_timestamp": relation.get("timestamp"),
        "relation_tags": relation.get("tags", {}),
        "member_count": len(members),
        "member_inventory": member_rows,
        "way_member_count": sum(1 for m in members if m.get("type") == "way"),
        "non_way_member_count": sum(1 for m in members if m.get("type") != "way"),
        "main_track_candidates": candidate_rows[:len(main_candidates)],
        "pit_lane_candidates": candidate_rows[len(main_candidates):],
        "main_track_topology": _components(main_candidates),
        "pit_lane_topology": _components(pit_candidates),
        "unresolved_non_raceway_members_with_roles": unresolved_raceway,
        "node_count_downloaded": len(nodes_by_id),
        "node_coordinates": node_rows,
        "decision": (
            "CANDIDATE_GEOMETRY_EXTRACTED_REQUIRES_INDEPENDENT_TRACK_LAYOUT_CHECK"
            if main_candidates else
            "NO_MAIN_TRACK_CENTERLINE_MEMBER_TAGGED_HIGHWAY_RACEWAY"
        ),
        "safety_note": "No resampling, interpolation, V361 modification, or simulation calibration is performed.",
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("V367/imola_relation_audit_v367.json"))
    args = parser.parse_args()
    data = json.loads(args.input.read_text()) if args.input else fetch_relation_full()
    result = audit_relation_v367(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: result[k] for k in (
        "relation_id", "relation_version", "member_count", "way_member_count",
        "non_way_member_count", "main_track_topology", "pit_lane_topology", "decision"
    )}, indent=2))

if __name__ == "__main__":
    main()
