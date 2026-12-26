"""Builds data/recovered_results.json from the saved history of data/seen_events.json. Copies only, computes nothing.
Needs /tmp/lib.py style access to a full clone; S.pkl = one saved version in 72, R.pkl = versions around first sight."""
import sys; sys.path.insert(0,'/tmp')
from lib import *
import pickle
now={e['id']:e for e in json.load(open('/tmp/n.json'))['events']}; lost,S=pickle.load(open('/tmp/S.pkl','rb')); R=pickle.load(open('/tmp/R.pkl','rb')); out=pickle.load(open('/tmp/out.pkl','rb'))
ts=lambda s:D.fromisoformat(s).timestamp(); u=lambda t:D.fromtimestamp(int(t),timezone.utc).isoformat()
OK=('hit','miss','partial','no_clear_move')
src={k:max(x for x in S if k in S[x] and (T[x]-ts(now[k]['first_seen']))/86400<=29.5) for k in lost}
fs=ts(now['BTC-20261126-01']['first_seen']); r1=bisect.bisect_left(T,fs+29.5*86400)-1
O=fetch(sorted(set(src.values())|{r1})); full={i:load(o) for i,o in O.items()}
def entry(k,i,kind):
    e=now[k]; f=e['prediction']['forecast']; s=full[i][k]; r=s['outcome']['result']
    assert s['first_seen']==e['first_seen'] and s['prediction']['direction']==e['prediction']['direction'] and s['prediction']['forecast']==f
    assert r['final'] and r['verdict'] in OK and 'recovered' not in r
    d=dict(id=k,kind=kind,first_seen=e['first_seen'],direction=e['prediction']['direction'],forecast_made=f['made'],
           made_after_event='made after the event' in (f.get('note')or''),result=r,
           source={'commit':C[i][0],'blob':O[i],'saved':u(T[i])})
    if kind=='recovered':
        v=out[k]; d['first_saved']={'commit':v['birth'][0],'time':u(v['birth'][1])}; d['forecast_first_saved']={'commit':v['made'][0],'time':u(v['made'][1])}
        b=next(R[x][k] for x in sorted(R) if k in R[x]); bd=(b['pred']or{}).get('direction')
        if bd!=d['direction']: d['direction_when_first_saved']=bd
        fin=[(x,(S[x][k]['res']or{})) for x in sorted(S) if k in S[x] and T[x]<T[i]]; early=[(x,q) for x,q in fin if q.get('final') and q['verdict']!=r['verdict']]
        if early: d['earlier_verdict']={'verdict':early[0][1]['verdict'],'commit':C[early[0][0]][0],'saved':u(T[early[0][0]])}
    return d
L=[entry(k,src[k],'recovered') for k in lost]+[entry('BTC-20261126-01',r1,'repaired')]
L.sort(key=lambda d:(d['first_seen'],d['id'])); assert len({d['id'] for d in L})==163
json.dump({'about':'Finished forecast results copied unchanged from earlier saved versions of data/seen_events.json. "recovered": lost after 30 days. "repaired": start price spoiled at day 30. Read by recover_results.py; never edit by hand.','results':L},open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
import collections; print(collections.Counter((d['kind'],d['made_after_event'],d['result']['verdict']) for d in L)); print([(d['id'],d.get('earlier_verdict',{}).get('verdict'),d.get('direction_when_first_saved'),d['result']['verdict']) for d in L if 'earlier_verdict' in d or 'direction_when_first_saved' in d])
