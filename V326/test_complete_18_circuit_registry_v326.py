import json
from pathlib import Path

def validate(data):
    rows=data['circuits']
    assert len(rows)==18 and len({r['slug'] for r in rows})==18
    counts={k:sum(r['source_class']==k for r in rows) for k in ['V183_BROAD_MEASURED','RAW_AUXILIARY_ONLY','AGGREGATE_AUXILIARY_ONLY','GEOMETRY_ONLY']}
    assert counts=={'V183_BROAD_MEASURED':9,'RAW_AUXILIARY_ONLY':4,'AGGREGATE_AUXILIARY_ONLY':3,'GEOMETRY_ONLY':2}
    assert data['summary']['v183_distance_cells']==54
    japan=next(r for r in rows if r['slug']=='japan')
    assert japan['v183_broad_distances_m']['acceleration_out']==3833.2
    assert japan['v183_broad_distances_m']['acceleration_relaunch']==4438.7
    assert next(r for r in rows if r['slug']=='hockenheim')['v183_broad_distances_m'] is None
    assert next(r for r in rows if r['slug']=='nurburgring')['v183_broad_distances_m'] is None
    assert data['summary']['openf1_qualifying_circuits_recovered']==12
    assert data['summary']['openf1_selected_laps']==72
    return counts

if __name__=='__main__':
    p=Path(__file__).with_name('complete_18_circuit_registry_v326.json')
    data=json.loads(p.read_text(encoding='utf-8'))
    print(json.dumps({'counts':validate(data),'summary':data['summary']},ensure_ascii=False))
