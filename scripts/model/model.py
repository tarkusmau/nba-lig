# Sezon oncesi draft fiyatlari (lig draftı, sabit)
import json
f=lambda v:float(str(v).replace(',','')) if v not in(None,'-','') else 0.0
R=json.load(open('/tmp/n_rosters.json'))['teams']
DR={p['name']:p.get('draft') for pl in R.values() for p in pl}
