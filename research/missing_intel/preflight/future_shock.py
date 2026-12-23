"""Change only the future and require identical facts, on every real forecast. usage: future_shock.py <data dir> <journal> <code under test>"""
import copy,json,sys
from datetime import timedelta
from pathlib import Path
sys.path.insert(0,sys.argv[3])
from paper import gates
from paper.util import parse_time as P
ev=gates._all_events(Path(sys.argv[1])/'seen_events.json'); J=json.load(open(sys.argv[2]))['items']
n=bad=nosrc=0
for e,p,f,made in gates._forecasts(ev):
    a=gates.known_at(e,made); x=copy.deepcopy(e)
    if not e.get('sources'): nosrc+=1; continue
    for h in (1/60,3,48): x['sources'].append(dict(organisation=f'Future {h}',published=(made-timedelta(days=9)).isoformat(),found_at=(made+timedelta(hours=h)).isoformat()))
    x['earliest_report']=(made-timedelta(days=9)).isoformat(); x['state']='future'; x['outcome']={'d1':99}
    n+=1; bad+=gates.known_at(x,made)!=a
early=sum(P(r['recorded_at'])<P(r['made'])+timedelta(hours=r['window_h']) for r in J.values())
print(dict(forecasts_shocked=n,facts_changed=bad,market_signals_without_reports=nosrc,records=len(J),recorded_before_window_end=early))
