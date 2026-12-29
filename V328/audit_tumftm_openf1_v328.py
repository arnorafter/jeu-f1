from __future__ import annotations
import argparse, csv, gzip, json
from pathlib import Path
from datetime import datetime
import numpy as np
from V193.audit_full_lap_centerline_v193 import rigid_icp_diagnostics, path_length, GPS_COORDINATE_SCALE_TO_METERS

RAW_TO_GEOMETRY = {
 "abu_dhabi":"Abu Dhabi","australia":"Australie","austria":"Autriche",
 "barcelona":"Espagne","brazil":"Brésil","canada":"Canada","china":"Chine",
 "japan":"Japon","mexico":"Mexique","zandvoort":"Zandvoort","austin":"États-Unis (COTA)"
}
def read_gps(path):
 with gzip.open(path,"rt",newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
 stamps=[r["date"] for r in rows]
 parsed=[datetime.fromisoformat(x.replace("Z","+00:00")) for x in stamps]
 if parsed != sorted(parsed): raise ValueError(f"Unordered timestamps: {path}")
 pts=np.asarray([[float(r["x"]),float(r["y"])] for r in rows],dtype=float)*GPS_COORDINATE_SCALE_TO_METERS
 if len(pts)<20 or not np.isfinite(pts).all(): raise ValueError(f"Invalid GPS points: {path}")
 return pts
def audit(raw_root, geometry_path):
 geometry=json.loads(geometry_path.read_text(encoding="utf-8"))
 tracks={x["circuit"]:x for x in geometry["tracks"]}
 rows=[]; laps=[]
 for slug, gname in RAW_TO_GEOMETRY.items():
  track=tracks.get(gname)
  files=sorted((raw_root/slug).glob("driver_*_lap_*/location.csv.gz"))
  if track is None:
   rows.append({"circuit":slug,"geometry_name":gname,"status":"NO_TUMFTM_CENTERLINE","laps_found":len(files)})
   continue
  center=np.asarray(track["points"],dtype=float)
  clen=path_length(center,closed=True)
  metrics=[]
  for file in files:
   gps=read_gps(file); m=rigid_icp_diagnostics(gps,center)
   lap={"circuit":slug,"geometry_name":gname,"lap_ref":file.parent.name,"gps_samples":len(gps),
        "gps_open_path_length_m":round(path_length(gps),3),"centerline_length_m":round(clen,3),
        "gps_to_centerline_length_pct":round(100*path_length(gps)/clen,3),**m,
        "status":"DIAGNOSTIC_ONLY_NO_PROMOTION"}
   laps.append(lap); metrics.append(lap)
  rows.append({"circuit":slug,"geometry_name":gname,"geometry_points":len(center),
    "centerline_length_m":round(clen,3),"laps_found":len(metrics),
    "max_alignment_rmse_m":max((x["alignment_rmse_m"] for x in metrics),default=None),
    "median_alignment_rmse_m":round(float(np.median([x["alignment_rmse_m"] for x in metrics])),3) if metrics else None,
    "max_p95_distance_m":max((x["p95_distance_m"] for x in metrics),default=None),
    "min_centerline_coverage_pct":min((x["unique_centerline_vertex_coverage_pct"] for x in metrics),default=None),
    "min_direction_consistency_pct":min((x["direction_consistency_pct"] for x in metrics),default=None),
    "status":"DIAGNOSTIC_ONLY_NO_PROMOTION"})
 return {"version":"V328","geometry_source":geometry.get("source"),"geometry_source_commit":geometry.get("source_commit"),
  "geometry_license":geometry.get("license"),"geometry_attribution":geometry.get("attribution"),
  "method":{"alignment":"V193 rigid multi-start ICP","gps_scale_to_meters":GPS_COORDINATE_SCALE_TO_METERS,
  "interpolation":False,"pass_thresholds":None,"policy":"diagnostic only; does not replace V182 or promote measured six-feature distances"},
  "summary":{"target_circuits":len(RAW_TO_GEOMETRY),"circuits_with_centerline":sum(x.get("geometry_points",0)>0 for x in rows),
  "laps_aligned":len(laps),"circuits_without_centerline":sum(x["status"]=="NO_TUMFTM_CENTERLINE" for x in rows)},
  "circuits":rows,"laps":laps}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--raw-root",type=Path,required=True)
 p.add_argument("--geometry",type=Path,default=Path("V141/tumftm_track_centerlines_v141.json"))
 p.add_argument("--output",type=Path,default=Path("V328/tumftm_openf1_alignment_diagnostics_v328.json"))
 a=p.parse_args(); result=audit(a.raw_root,a.geometry)
 a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 print(json.dumps(result["summary"],ensure_ascii=False))
 for row in result["circuits"]: print(json.dumps(row,ensure_ascii=False))
if __name__=="__main__": main()
