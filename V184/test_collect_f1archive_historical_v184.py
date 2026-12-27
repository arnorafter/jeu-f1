import numpy as np
from V184.collect_f1archive_historical_v184 import (
    infer_coordinate_scale, path_length, select_six_best_laps,
    prepare_polyline_index, nearest_points_on_polyline,
)

def test_coordinate_scale_is_selected_only_for_supported_orders_of_magnitude():
    assert infer_coordinate_scale(1.01)==1.0
    assert infer_coordinate_scale(9.9)==0.1
    assert infer_coordinate_scale(3.0) is None

def test_path_length_is_open_sampled_path_not_artificially_closed():
    assert abs(path_length([0,10,10],[0,0,10])-20.0)<1e-9

def test_selects_six_fastest_green_accurate_laps_from_top_six_qualifiers():
    results=[{"position":i,"driver_number":str(i),"abbreviation":f"D{i}"} for i in range(1,7)]
    laps=[]
    for i in range(1,7):
        laps.append({"driver":str(i),"lap":i+10,"lap_time_ns":70_000_000_000+i*1_000_000,
                     "is_accurate":True,"deleted":False,"pit_in_ns":None,"pit_out_ns":None,
                     "track_status":"1","start_ns":100_000_000_000,"end_ns":170_000_000_000})
    laps.append({"driver":"1","lap":99,"lap_time_ns":1,"is_accurate":True,"deleted":True,
                 "pit_in_ns":None,"pit_out_ns":None,"track_status":"1","start_ns":1,"end_ns":2})
    laps.append({"driver":"2","lap":98,"lap_time_ns":1,"is_accurate":True,"deleted":False,
                 "pit_in_ns":None,"pit_out_ns":None,"track_status":"2","start_ns":1,"end_ns":2})
    selected=select_six_best_laps(results,laps)
    assert len(selected)==6
    assert [x["driver"] for x in selected]==["1","2","3","4","5","6"]
    assert all(x["lap"]==int(x["driver"])+10 for x in selected)

def test_candidate_index_projection_matches_brute_force_for_circle():
    theta=np.linspace(0,2*np.pi,80,endpoint=False)
    center=np.column_stack([100*np.cos(theta),60*np.sin(theta)])
    points=np.array([[110,5],[-50,70],[0,-90]],dtype=float)
    index=prepare_polyline_index(center,1.0)
    d,_,_=nearest_points_on_polyline(points,index)
    a=center
    v=np.roll(center,-1,axis=0)-a
    w=points[:,None,:]-a[None,:,:]
    t=np.clip(np.sum(w*v[None,:,:],axis=2)/np.sum(v*v,axis=1)[None,:],0,1)
    q=a[None,:,:]+t[:,:,None]*v[None,:,:]
    exact=np.min(np.linalg.norm(points[:,None,:]-q,axis=2),axis=1)
    assert np.allclose(d,exact,atol=1e-9)
