"""V370 — consolidate Imola geometry evidence and close the audit conservatively.

This is an additive evidence gate. It never edits V361 or promotes OSM geometry
into the active GP centerline.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

HISTORICAL_VARIANTE_BASSA_ANCHOR = (11.7180389, 44.3439)  # Wikimedia Commons geotag
EXPECTED_BASSA_WAYS = {176764793, 1025616646, 1025616647}


def _inside_bbox(point: tuple[float, float], bbox: dict[str, float]) -> bool:
    lon, lat = point
    return bbox["west"] <= lon <= bbox["east"] and bbox["south"] <= lat <= bbox["north"]


def close_imola_geometry_v370(
    cross_source: dict[str, Any], bassa: dict[str, Any]
) -> dict[str, Any]:
    if cross_source.get("official_gp") != "Imola":
        raise ValueError("cross-source report must describe Imola")
    if cross_source.get("decision") != "KEEP_V361_GEOMETRY_UNCHANGED_NO_INTERPOLATION":
        raise ValueError("V368 decision does not preserve the approved V361 geometry")
    lengths = cross_source["lengths_m"]
    if abs(float(lengths["fia_official_reference"]) - 4909.0) > 0.1:
        raise ValueError("unexpected FIA length reference")
    long_segment = cross_source["v361_longest_segment"]
    osm_segment = cross_source["osm_longest_segment"]
    if abs(float(long_segment["length_m"]) - 427.28) > 0.1:
        raise ValueError("V361 longest Imola segment changed; manual review required")
    if abs(float(osm_segment["length_m"]) - 402.663) > 0.1:
        raise ValueError("OSM counterpart segment changed; manual review required")
    if bassa.get("classification") != "DETACHED_VARIANTE_BASSA_ALTERNATIVE_GEOMETRY_NOT_CURRENT_GP_LOOP":
        raise ValueError("V369 does not identify a detached alternative Variante Bassa component")
    ids = {int(row["way_id"]) for row in bassa.get("ways", [])}
    if ids != EXPECTED_BASSA_WAYS:
        raise ValueError("the three expected Variante Bassa ways are not present exactly once")
    bbox = bassa["bbox_lon_lat"]
    anchor_inside = _inside_bbox(HISTORICAL_VARIANTE_BASSA_ANCHOR, bbox)
    if not anchor_inside:
        raise ValueError("historical Variante Bassa georeference no longer overlaps the OSM component extent")
    if float(bassa["total_length_m"]) < 100 or float(bassa["total_length_m"]) > 300:
        raise ValueError("detached Variante Bassa component length is outside the reviewed envelope")

    return {
        "version": "V370",
        "official_gp": "Imola",
        "audit_status": "CLOSED_WITH_EXPLICIT_GEOMETRY_LIMITATIONS",
        "active_gp_centerline": {
            "source": "V361 unchanged",
            "length_m": lengths["v361"],
            "fia_reference_m": lengths["fia_official_reference"],
            "difference_to_fia_m": lengths["v361_minus_fia"],
            "decision": "KEEP_AS_IS; NO_INTERPOLATION_OR_POINT_MOVEMENT",
        },
        "long_segment_review": {
            "v361_index": long_segment["index"],
            "v361_length_m": long_segment["length_m"],
            "chainage_start_m": 2923.66,
            "chainage_end_m": 3350.94,
            "location": "after Acque Minerali, on the approach towards Variante Alta",
            "osm_counterpart_length_m": osm_segment["length_m"],
            "osm_endpoint_node_ids": [osm_segment["start_node_id"], osm_segment["end_node_id"]],
            "endpoint_offsets_m": cross_source["nearest_osm_distance_to_v361_segment_endpoints_m"],
            "heading_deltas_deg": [osm_segment["entry_heading_delta_deg"], osm_segment["exit_heading_delta_deg"]],
            "conclusion": "LONG_STRAIGHT_OR_GENTLE_CURVE_SUPPORTED; MIDSEGMENT_CURVATURE_NOT_CERTIFIED",
            "not_tamburello": True,
        },
        "historical_variante_bassa": {
            "osm_way_ids": sorted(EXPECTED_BASSA_WAYS),
            "osm_component_length_m": bassa["total_length_m"],
            "osm_bbox_lon_lat": bbox,
            "historical_reference_anchor_lon_lat": list(HISTORICAL_VARIANTE_BASSA_ANCHOR),
            "historical_anchor_inside_osm_bbox": anchor_inside,
            "historical_evidence": [
                "Autodromo Imola official history: Variante Bassa constructed in 1972.",
                "Wikimedia Commons archival photo metadata: Summer 1973, new Variante Bassa layout, last chicane before start-finish, nearing completion; source cited as Autosprint 3–10 September 1973.",
                "Wikimedia Commons/Wikidata location anchor for Variante Bassa lies inside the extracted OSM component bounding box.",
                "Autodromo Imola official circuit page: Nuova Variante Bassa built in 2009 for motorcycle homologation, neutralizing the slight right-hand bend used by cars.",
            ],
            "conclusion": "HISTORICAL_VARIANTE_BASSA_SITE_MATCH_SUPPORTED; EXACT_WAY_BY_WAY_HISTORICAL_LAYOUT_MATCH_NOT_PROVEN",
            "decision": "PRESERVE_AS_SEPARATE_HISTORICAL_VARIANT; DO_NOT_ADD_TO_ACTIVE_GP_LOOP",
        },
        "overall_decision": "IMOLA_GEOMETRY_AUDIT_CLOSED; V361_UNCHANGED; HISTORICAL_VARIANT_RETAINED_SEPARATELY",
        "limitations": [
            "The 427.28 m V361 chord has a matching 402.663 m OSM chord and aligned end headings, but neither source samples its interior; zero curvature is not certified.",
            "The historical georeference confirms the Variante Bassa site, not a point-for-point match between current OSM ways and the complete 1973 layout.",
            "The 2009 Nuova Variante Bassa remains a distinct documented intervention; the extracted ways are not assigned to its precise geometry.",
            "No active centerline, race length, circuit width, lap time, coefficient, physics, or sporting rule is modified.",
        ],
        "sources": {
            "autodromo_history": "https://www.autodromoimola.it/storia/",
            "autodromo_track": "https://www.autodromoimola.it/tracciato/",
            "commons_category": "https://commons.wikimedia.org/wiki/Category:Variante_Bassa_(Imola)",
            "commons_1973_photo": "https://commons.wikimedia.org/wiki/File:Imola_Circuit_-_Variante_Bassa_-_Summer_1973.jpg",
            "fia_2025_reference": "https://www.fia.com/sites/default/files/decision-document/2025%20Imola%20Event%20-%20Circuit%20Map%20Imola%202025.pdf",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cross-source", type=Path, required=True)
    parser.add_argument("--variante-bassa", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V370/imola_geometry_closure_v370.json"))
    args = parser.parse_args()
    result = close_imola_geometry_v370(
        json.loads(args.cross_source.read_text()),
        json.loads(args.variante_bassa.read_text()),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
