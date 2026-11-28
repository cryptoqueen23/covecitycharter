"""Validate registry and archived evidence without network access."""
import csv, json, hashlib, pathlib, re
from collections import Counter
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate():
    rows=json.loads((ROOT/'data/ordinance_registry.json').read_text())
    with (ROOT/'data/ordinance_registry.csv').open(newline='') as f:
        csvrows=list(csv.DictReader(f))
    assert len(rows)==len(csvrows), 'CSV/JSON count mismatch'
    for a,b in zip(rows,csvrows):
        assert {k:str(v) for k,v in a.items()}==b, 'CSV/JSON mismatch'
        assert re.fullmatch(r'\d{4}-\d+(?:\(Res\.\))?',a['ordinance']), a
        assert a['codification'] in ('Included','Omitted'),a
        assert 1<=a['pdf_page']<=45,a
    state=json.loads((ROOT/'archive/wayback/index.json').read_text())
    for item in state['captures'].values():
        p=(ROOT/item['path']).resolve()
        assert p.is_relative_to(ROOT/'archive/wayback'), 'Invalid evidence path'
        assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],p
    links=json.loads((ROOT/'data/evidence-links.json').read_text())
    for d in links['documents']:
        p=(ROOT/d['path']).resolve()
        assert p.is_relative_to(ROOT/'archive')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256'],p
        assert all(r in rows for r in d['index_matches'])
    print('Registry:',len(rows),'distinct:',len({r['ordinance'] for r in rows}))
    print('Codification:',dict(Counter(r['codification'] for r in rows)))
    print('Capture records checked:',len(state['captures']))
if __name__=='__main__': validate()
