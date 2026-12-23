"""How inputs/removed_forecasts.json was made (needs a full-history bare clone of the repo at /tmp/mi1/pipeline/full.git):
for every event MINT deleted since 17 Nov, read data/seen_events.json from the last commit before the deletion."""
import json,subprocess,bisect
from datetime import datetime
P=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
d=json.load(open('/home/user/mint/data/seen_events.json'));have={e['id'] for e in d['events']}
G=['git','-C','/tmp/mi1/pipeline/full.git']
L=[l.split() for l in subprocess.run(G+['log','--format=%H %ct','--','data/seen_events.json'],capture_output=True,text=True).stdout.splitlines()][::-1]
ts=[int(t) for _,t in L]
rm=[x for x in d['removed'] if P(x['removed_at'])>=P('2026-11-17T00:00:00Z')]
print(len(d['removed']),len(rm),len(L))
need={}
for x in rm:
  i=bisect.bisect_left(ts,P(x['removed_at']))-1   # last commit before the removal run
  need.setdefault(L[i][0],[]).append(x)
print('blobs',len(need))
out=[]
for h,xs in need.items():
  try: s=json.loads(subprocess.run(G+['show',h+':data/seen_events.json'],capture_output=True,text=True).stdout)
  except Exception as e: print('fail',h,e);continue
  E={e['id']:e for e in s['events']}
  for x in xs:
    e=E.get(x['id'])
    if not e: print('not found',x['id'],x['removed_at'],x['reason'][:40]);continue
    f=(e.get('prediction')or{}).get('forecast')
    out.append(dict(removed_at=x['removed_at'],reason=x['reason'],commit=h,event={k:e.get(k) for k in('id','asset','factor','title','state','first_seen','earliest_report','market_triggered')},
      sources=[{k:s_.get(k) for k in('organisation','published','found_at')} for s_ in e['sources']],direction=(e.get('prediction')or{}).get('direction'),alert_direction=(e.get('decision')or{}).get('expected_direction'),forecast={k:f.get(k) for k in('made','mid','low','high','window_hours','probability','sigma','note')} if f else None))
json.dump(out,open('removed.json','w'),indent=0)
import collections
print(len(out),collections.Counter((bool(o['forecast']) and not (o['forecast'] or {}).get('note'),o['event']['state'],o['direction']) for o in out))
