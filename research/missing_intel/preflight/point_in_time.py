"""Point-in-time audit: every journal record vs data/seen_events.json as MINT had committed it just after the forecast."""
# usage: point_in_time.py <journal opportunities.json> <full-history bare clone> <code under test> <output json>
import json,subprocess,bisect,sys,collections
sys.path.insert(0,sys.argv[3])
from paper import gates
from paper.util import parse_time as P
new=json.load(open(sys.argv[1]))['items']
G=['git','-C',sys.argv[2]]
L=[l.split() for l in subprocess.run(G+['log','--format=%H %ct','--','data/seen_events.json'],capture_output=True,text=True).stdout.splitlines()]
L.sort(key=lambda x:int(x[1])); ts=[int(t) for _,t in L]
todo=collections.defaultdict(list)
for k,r in new.items(): todo[bisect.bisect_left(ts,P(r['made']).timestamp())].append(r)
c=subprocess.Popen(G+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def blob(i):
    c.stdin.write((L[i][0]+':data/seen_events.json\n').encode()); c.stdin.flush()
    n=int(c.stdout.readline().split()[2]); b=c.stdout.read(n); c.stdout.read(1)
    return {e['id']:e for e in json.loads(b)['events']}
out=[];pend=dict(todo)
for i in sorted(todo):
    rows=todo[i]
    for j in range(i,min(i+4,len(L))):
        E=blob(j); left=[]
        for r in rows:
            e=E.get(r['id']); f=((e or {}).get('prediction') or {}).get('forecast') or {}
            if not f or P(f['made'])!=P(r['made']): left.append(r); continue
            made=P(r['made'])
            orgs=len({s['organisation'] for s in e['sources'] if s.get('organisation')}) or 1
            age=(made-P(e['earliest_report'])).total_seconds()/60
            fr=r.get('first_recorded') or {}
            out.append(dict(id=r['id'],lag=ts[j]-made.timestamp(),src=orgs==r['sources'],age=abs(age-r['features']['news_age_min'])<=.1,
              osrc=orgs==fr.get('sources',r['sources']),oage=abs(age-fr.get('news_age_min',r['features']['news_age_min']))<=.1,
              dir=e['prediction']['direction']==r['direction'],mid=round(abs(f['mid']),4)==r['forecast_pct'],prob=f['probability']==r['probability'],
              win=f['window_hours']==r['window_h'],factor=e['factor']==r['factor'],title=e['title'][:160]==r['title'],state=(e['state'],r['state']),
              rel=gates.relevance(e['title'],e['factor'])[0]==r['gates']['relevant'],s=(orgs,r['sources']),a=(round(age,1),r['features']['news_age_min']),
              t=(e['title'],r['title'])))
        rows=left
        if not rows: break
    for r in rows: out.append(dict(id=r['id'],nf=True))
json.dump(out,open(sys.argv[4],'w'))
ok=[o for o in out if not o.get('nf')]
print(len(new),'found',len(ok),'max lag s',max(o['lag'] for o in ok))
for k in('src','age','osrc','oage','dir','mid','prob','win','factor','title','rel'): print(k,sum(not o[k] for o in ok))
print('state',collections.Counter(o['state'] for o in ok))
for o in ok:
    if not(o['src'] and o['age'] and o['rel']): print(o['id'],round(o['lag']),o['s'],o['a'],o['rel'],[x[:70] for x in o['t']] if not o['rel'] else '')
