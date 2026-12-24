# keep only timestamps+closes before 1 Jul 2025; Yahoo's "meta" block carries live quotes, so delete it
import json,glob,datetime as D,csv
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York')
for f in glob.glob('data/*.json'):
    r=json.load(open(f))['chart']['result'][0]; q=r['indicators']; c=q['quote'][0]['close']; a=q.get('adjclose',[{'adjclose':c}])[0]['adjclose']
    rows={}
    for t,x,y in zip(r['timestamp'],c,a):
        d=D.datetime.fromtimestamp(t,NY).date()
        if x is None or d>=D.date(2025,7,1): continue
        rows[d.isoformat()]=(x,y)
    n=f.replace('.json','.csv'); w=csv.writer(open(n,'w')); w.writerow(['date','close','adj'])
    for d in sorted(rows): w.writerow([d,*rows[d]])
    print(n,len(rows),min(rows),max(rows),sum(x is None for x in c),sum(D.date.fromisoformat(d).weekday()>4 for d in rows))
