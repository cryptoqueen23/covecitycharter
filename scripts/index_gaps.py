"""Report index gaps, not findings of missing enacted laws."""
import json,pathlib,re
from collections import defaultdict
ROOT=pathlib.Path(__file__).resolve().parents[1]
def analyze(rows):
    groups=defaultdict(list)
    for r in rows: groups[r['ordinance']].append(r)
    years=defaultdict(set)
    for key in groups:
        m=re.fullmatch(r'(\d{4})-(\d+)',key)
        if m: years[m[1]].add(int(m[2]))
    return {'coverage_note':'Internal numbering gaps only; adoption and completeness unknown.',
            'duplicates':[{'number':k,'entries':v} for k,v in groups.items() if len(v)>1],
            'internal_gaps':[f'{y}-{n}' for y,ns in sorted(years.items()) for n in range(min(ns),max(ns)+1) if n not in ns]}
if __name__=='__main__':
    print(json.dumps(analyze(json.loads((ROOT/'data/ordinance_registry.json').read_text())),indent=2))
