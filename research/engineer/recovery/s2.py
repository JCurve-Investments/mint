import sys; sys.path.insert(0,'/tmp'); from lib import *; import pickle,collections
from concurrent.futures import ProcessPoolExecutor as P
now={e['id']:e for e in json.load(open('/tmp/n.json'))['events']}; lost,_=pickle.load(open('/tmp/S.pkl','rb'))
ts=lambda s:D.fromisoformat(s).timestamp()
need=set()
for k in lost:
    e=now[k]; i=bisect.bisect_left(T,ts(e['first_seen'])); need|={i-1,i,i+1}
    j=bisect.bisect_left(T,ts(e['prediction']['forecast']['made'])); need|={j-1,j,j+1}
    q=bisect.bisect_left(T,ts(e['first_seen'])+29.9*86400)-1; need.add(q)      # last file saved before the start leaves the 30-day window
need={i for i in need if 0<=i<len(C)}
def one(a):
    i,o=a; m=load(o); return i,{k:dict(first_seen=m[k]['first_seen'],pred=m[k].get('prediction'),res=(m[k].get('outcome')or{}).get('result'),out={q:v for q,v in (m[k].get('outcome')or{}).items() if q in('effect','effect_reason','old_effect')},state=m[k]['state']) for k in lost if k in m}
if __name__=='__main__':
    o=fetch(sorted(need)); print(len(need),flush=True)
    with P(4) as ex: R=dict(ex.map(one,o.items(),chunksize=8))
    pickle.dump(R,open('/tmp/R.pkl','wb')); pickle.dump(o,open('/tmp/O.pkl','wb'))
