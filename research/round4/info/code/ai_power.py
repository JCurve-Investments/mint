"""The AI reader's log: counts, stamps and the sample needed. No price, no outcome field is read. usage: ai_power.py seen.json votes.jsonl"""
from com import *
s=json.load(open(sys.argv[1]))['events'];v=[json.loads(l) for l in open(sys.argv[2])]
d=pd.DataFrame([(e['asset'],e['first_seen'][:10],e['analysis']['direction'],e['prediction']['direction'],e['state']) for e in s],columns=['a','d','x','y','st']);days=(pd.to_datetime(d.d).max()-pd.to_datetime(d.d).min()).days+1;ad=d.groupby(['a','d']).size();pd_=len(ad)/days
O=dict(events=len(s),by_asset=d.a.value_counts().to_dict(),days=days,asset_days=len(ad),said_down=float((d.x=='down').mean()),asset_days_with_both_directions=float((d.groupby(['a','d']).x.nunique()>1).mean()),rules_changed_direction=int((d.x!=d.y).sum()),exact_clock_records=len(v),exact_clock_events=len({r['event'] for r in v}),first_exact=v[0]['asked'][:16])
N={}
for h in(.52,.53,.55,.58,.60):
    for nm,z in(('one test',1.645),('three tests',2.13)): n=(z*.5+.84*(h*(1-h))**.5)**2/(h-.5)**2;N[f'hit rate {h}, {nm}']=dict(asset_days=round(n),events_at_todays_pace=round(n*len(s)/len(ad)),months=round(n/pd_/30.4,1))
O['needed']=N;dis=O['rules_changed_direction'];O['override rule: months to 200 changed calls']=round(200/dis*days/30.4,1);h=.5+.1/2/np.array([1.6,.7]);O['hit rate that only pays .1% a trade, Bitcoin and gold with an average day of 1.6 and .7%']=h.round(3).tolist();save('ai_power.json',O);print(json.dumps(O,indent=0,default=str))
