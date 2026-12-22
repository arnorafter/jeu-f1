import json
from pathlib import Path
import numpy as np
from v183_event_definition_comparison import align_and_project, corner_zones, THRESH

def test_kabsch_alignment_and_progress_on_synthetic_track():
    n=240
    theta=np.linspace(0,2*np.pi,n,endpoint=False)
    radius=420+70*np.sin(3*theta)+35*np.cos(5*theta)
    center=np.column_stack([radius*np.cos(theta),0.72*radius*np.sin(theta)])
    seglen=np.sqrt(np.sum((np.roll(center,-1,axis=0)-center)**2,axis=1))
    angle=np.deg2rad(37)
    rot=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
    gps=center[::2]@rot+np.array([1200.0,-800.0])
    _,progress,rmse,length,direction=align_and_project(gps,center,seglen)
    assert rmse<10.0
    assert direction==1
    assert progress[-1]>length*0.95
    assert np.all(np.diff(progress)>=0)

def test_post_corner_zones_are_disjoint_and_follow_corner_end():
    points=[{'ds':10.0} for _ in range(12)]
    portions=[
      {'type':'Virage lent','start_m':0.0,'length_m':20.0,'radius_median_m':40.0},
      {'type':'Virage moyen','start_m':40.0,'length_m':20.0,'radius_median_m':70.0},
    ]
    _,out,rel=corner_zones(points,portions,'strict')
    assert bool(out[3])
    assert bool(rel[7])
    assert not np.any(out&rel)
    assert not out[1] and not rel[5]

def test_fixed_braking_threshold():
    assert THRESH==22.222222

def test_checked_in_comparison_has_no_double_counting():
    path=Path(__file__).with_name('v183_event_definition_comparison_v183.json')
    data=json.loads(path.read_text())
    assert data['scope']['circuits']==9
    assert data['scope']['laps']==54
    for circuit in data['circuits']:
        cov=circuit['coverage']
        assert cov['strict_assigned_distance_m']<=cov['eligible_distance_m']+0.1
        assert cov['broad_assigned_distance_m']<=cov['eligible_distance_m']+0.1
        assert circuit['max_alignment_rmse_m']<10
    assert data['governance']['game_coefficients_modified'] is False
    assert data['governance']['game_driver_scores_inferred'] is False
