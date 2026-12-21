from __future__ import annotations
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, load_official_roster_v114
\nTARGETS = OFFICIAL_GPS
geometry = load_detailed_portion_geometry_v132()
out = {
    "source": "V132 committed geometry",
    "schema_version": geometry["schema_version"],
    "source_workbook": geometry["source_workbook"],
    "source_sheets": geometry["source_sheets"],
    "total_portions": geometry["portion_count"],
    "circuits": {}
}
for gp in TARGETS:
    rows = geometry["portions_by_gp"][gp]
    category_data = {}
    for category in ("Ligne droite", "Virage rapide", "Virage moyen", "Virage lent"):
        selected = [r for r in rows if r["category"] == category]
        category_data[category] = {
            "portion_count": len(selected),
            "distance_m": round(sum(r["length_m"] for r in selected), 3),
            "mean_radius_m": round(sum(r["radius_m"] for r in selected)/len(selected), 3) if selected else None,
            "min_radius_m": round(min((r["radius_m"] for r in selected), default=0), 3) if selected else None,
            "max_radius_m": round(max((r["radius_m"] for r in selected), default=0), 3) if selected else None,
        }
    # Consecutive same-category portions are grouped as geometric clusters.
    clusters = []
    for row in rows:
        if not clusters or clusters[-1]["category"] != row["category"]:
            clusters.append({"category": row["category"], "portion_count": 0, "distance_m": 0.0, "radii": []})
        c = clusters[-1]
        c["portion_count"] += 1
        c["distance_m"] += row["length_m"]
        c["radii"].append(row["radius_m"])
    for c in clusters:
        c["distance_m"] = round(c["distance_m"], 3)
        radii = c.pop("radii")
        c["mean_radius_m"] = round(sum(radii) / len(radii), 3)
    turns = [c for c in clusters if c["category"] != "Ligne droite"]
    braking_proxies = sum(1 for i,c in enumerate(clusters) if c["category"] != "Ligne droite" and i > 0 and clusters[i-1]["category"] == "Ligne droite")
    traction_proxies = sum(1 for i,c in enumerate(clusters[:-1]) if c["category"] != "Ligne droite" and clusters[i+1]["category"] == "Ligne droite")
    out["circuits"][gp] = {
        "portion_count": len(rows),
        "category_totals": category_data,
        "geometric_turn_clusters": len(turns),
        "braking_transition_proxies": braking_proxies,
        "traction_transition_proxies": traction_proxies,
        "clusters": clusters,
        "interpretation_warning": "Clusters and transition counts are geometric proxies, not audited counts of real corners, brake applications or throttle events."
    }
Path("v132_geometry_decoded_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: {gp: { "portion_count": v["portion_count"], "category_totals": v["category_totals"], "geometric_turn_clusters": v["geometric_turn_clusters"], "braking_transition_proxies": v["braking_transition_proxies"], "traction_transition_proxies": v["traction_transition_proxies"]} for gp,v in out["circuits"].items()} for k in ("circuits",)}, ensure_ascii=False, indent=2))
