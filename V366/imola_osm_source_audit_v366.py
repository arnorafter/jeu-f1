"""V366 — audit of candidate OpenStreetMap references for Imola."""
from __future__ import annotations
from typing import Any

def audit_osm_candidate_v366(candidate: dict[str, Any]) -> dict[str, Any]:
    """Classify whether a sourced OSM feature can be treated as a track centerline."""
    required = ("osm_type", "osm_id", "name", "tags", "source_url")
    if any(key not in candidate for key in required):
        raise ValueError("candidate is missing required provenance fields")
    if candidate["osm_type"] not in {"way", "relation"}:
        raise ValueError("OSM feature must be a way or relation")
    if isinstance(candidate["osm_id"], bool) or not isinstance(candidate["osm_id"], int) or candidate["osm_id"] <= 0:
        raise ValueError("osm_id must be a positive integer")
    if not isinstance(candidate["name"], str) or not candidate["name"].strip():
        raise ValueError("name must be a non-empty string")
    if not isinstance(candidate["tags"], dict):
        raise ValueError("tags must be an object")
    if not isinstance(candidate["source_url"], str) or not candidate["source_url"].startswith("https://"):
        raise ValueError("source_url must be an HTTPS URL")
    tags = candidate["tags"]
    result = {"osm_type": candidate["osm_type"], "osm_id": candidate["osm_id"]}
    if tags.get("building") == "grandstand" or tags.get("leisure") == "bleachers":
        return {**result, "status": "REJECTED_NOT_TRACK_GEOMETRY",
                "reason": "feature is mapped as a grandstand/bleachers, not a raceway centerline"}
    if tags.get("highway") == "raceway" and candidate["osm_type"] == "way":
        return {**result, "status": "RACEWAY_WAY_REQUIRES_GEOMETRY_REVIEW",
                "reason": "raceway semantics are present; coordinates, layout and continuity still require review"}
    if tags.get("type") == "circuit" and candidate["osm_type"] == "relation":
        return {**result, "status": "CIRCUIT_RELATION_REQUIRES_MEMBER_EXTRACTION",
                "reason": "relation identity is relevant, but member roles and ordered centerline geometry are not yet extracted"}
    return {**result, "status": "UNVERIFIED",
            "reason": "feature tags do not establish an ordered raceway centerline"}
