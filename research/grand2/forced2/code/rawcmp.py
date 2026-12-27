"""Raw daily files of the biggest event days against the old study's saved fills."""
from rep_report import *
r=pd.read_parquet(RUN+'rep_raw.parquet');r=r[r.lag==0];D=sorted(r.d.unique());q=pd.read_csv(OUT+'event_day_quality.csv');res=dict(days=len(D),list=D)
for v,dep,w in(('A0.08|br25live',.08,.001),('A0.05|br25live',.05,.005)):
    t=their(v,'2020-02','2025-06');t['d']=pd.to_datetime(t.ts,unit='ms').dt.strftime('%Y-%m-%d');t=t[t.d.isin(D)][['sym','ts','d','raw','btc','late','g','e','px']];x=r[r.depth==dep][['sym','ts','d','raw','btc','late','g']]
    # one position per coin runs over midnight: a day started fresh can differ in its first hours only
    j=x.merge(t,on=['sym','ts','d'],how='outer',suffixes=('','_o'),indicator=True);b=j[j._merge=='both'];res[v]=dict(both=len(b),mine_only=int((j._merge=='left_only').sum()),theirs_only=int((j._merge=='right_only').sum()),max_diff=float((b.raw-b.raw_o).abs().max()),diff_over_1bp=int(((b.raw-b.raw_o).abs()>1e-4).sum()),max_diff_btc=float((b.btc-b.btc_o).abs().max()),sum_mine=float(100*w*deep(x.assign(g=x.g)).sum()),sum_theirs=float(100*w*deep(t).sum()))
print({k:v for k,v in res.items()});print(q.to_string());json.dump(res,open(OUT+'replication_raw.json','w'),indent=1)
