import json
from pathlib import Path
import numpy as np
from V185.align_openf1_gps_to_centerline_v185 import (
    densify_closed_polyline, path_length, rigid_icp_alignment,
    prepare_polyline_index, nearest_points_on_polyline,
)

REPORT = Path(__file__).with_name("alignment_audit_v185.json")

def brute_force_point_to_polyline(points, centerline):
    a=centerline
    v=np.roll(centerline,-1,axis=0)-a
    denom=np.sum(v*v,axis=1)
    w=points[:,None,:]-a[None,:,:]
    t=np.clip(np.sum(w*v[None,:,:],axis=2)/np.maximum(denom[None,:],1e-12),0,1)
    projection=a[None,:,:]+t[:,:,None]*v[None,:,:]
    distances=np.linalg.norm(points[:,None,:]-projection,axis=2)
    chosen=np.argmin(distances,axis=1)
    rows=np.arange(len(points))
    return distances[rows,chosen],projection[rows,chosen]

def test_densification_preserves_polyline_length_and_caps_segment_size():
    points=np.array([[0.0,0.0],[10.0,0.0],[10.0,10.0],[0.0,10.0]])
    dense=densify_closed_polyline(points,1.0)
    assert len(dense)>len(points)
    assert np.max(np.linalg.norm(np.roll(dense,-1,axis=0)-dense,axis=1))<=1.000001
    assert abs(path_length(dense)-path_length(points))<1e-8

def test_spatial_shortlist_matches_exhaustive_exact_segment_projection():
    theta=np.linspace(0,2*np.pi,80,endpoint=False)
    centerline=np.column_stack([100*np.cos(theta),60*np.sin(theta)])
    rng=np.random.default_rng(42)
    points=rng.normal(size=(50,2))*100
    index=prepare_polyline_index(centerline,1.0)
    d_fast,q_fast,_=nearest_points_on_polyline(points,index)
    d_exact,q_exact=brute_force_point_to_polyline(points,centerline)
    assert np.allclose(d_fast,d_exact,atol=1e-9)
    assert np.allclose(q_fast,q_exact,atol=1e-9)

def test_rigid_alignment_on_exact_closed_reference():
    theta=np.linspace(0,2*np.pi,160,endpoint=False)
    reference=np.column_stack([100*np.cos(theta),100*np.sin(theta)])
    index=prepare_polyline_index(reference,1.0)
    gps=reference[::2]
    angle=np.deg2rad(31)
    rotation=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
    gps=gps@rotation+np.array([1200.0,-500.0])
    result=rigid_icp_alignment(gps,reference,index)
    assert result["alignment_rmse_m"]<0.5
    assert result["centerline_coverage_pct"]>95
    assert result["direction_consistency_pct"]>95

def test_v185_report_covers_all_12_v180_circuits_and_72_laps():
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    assert data["scope"]["circuits"]==12
    assert data["scope"]["laps"]==72
    assert len(data["circuits"])==12
    assert all(c["laps"]==6 and c["status"]=="pass" for c in data["circuits"])
    assert data["summary"]["pass"]==12
    assert data["summary"]["reject"]==0

def test_three_previous_v182_exclusions_now_pass_without_geometry_replacement():
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    by_name={c["circuit"]:c for c in data["circuits"]}
    for name in ("Abu Dhabi","Imola","Zandvoort"):
        assert by_name[name]["status"]=="pass"
        assert by_name[name]["max_alignment_rmse_m"]<10
    assert data["method"]["distance_metric"].startswith("Exact point-to-segment")

def test_all_quality_gates_and_governance():
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    for c in data["circuits"]:
        assert c["max_alignment_rmse_m"]<10
        assert c["min_centerline_coverage_pct"]>=95
        assert c["min_direction_consistency_pct"]>=95
        assert abs(c["length_error_pct"])<=1
    g=data["governance"]
    assert g["2024_drivers_are_instrumentation_only"]
    assert not g["game_driver_scores_used"]
    assert not g["pilot_seconds_calculated"]
    assert not g["coefficients_modified"]
    assert not g["qualification_characteristic_started"]
