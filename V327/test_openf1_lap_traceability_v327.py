import json
from pathlib import Path
p=Path(__file__).with_name('openf1_lap_traceability_v327.json')
d=json.loads(p.read_text(encoding='utf-8'))
rows=d['circuits']
assert len(rows)==12
assert len({r['slug'] for r in rows})==12
assert all(len(r['selected_laps'])==6 for r in rows)
assert d['summary']['selected_laps']==72
assert d['summary']['car_data_samples']==21701
assert d['summary']['location_samples']==22087
for c in rows:
    for lap in c['selected_laps']:
        assert lap['car_data_samples']>0 and lap['location_samples']>0
print(json.dumps(d['summary'],ensure_ascii=False))
