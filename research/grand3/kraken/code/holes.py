"""Are all trade numbers there inside every window that was asked for?"""
from ana import *
BL=pd.read_parquet(D+'blocks.parquet');n=0;bad=[]
for d in days:
    x=pd.read_parquet(D+f't/{d}.parquet').astype({'k':str});G={k:g.sort_values('id') for k,g in x.groupby('k')}
    for r in BL[(BL.day==d)&((BL.dip<=-.04)|BL.dip.isna()|(BL.ws=='XBT/USD'))].itertuples():
        if r.k not in G: continue
        g=G[r.k];need=(r.dip<=-.04) or np.isnan(r.dip);a=(r.a-(23 if need else 2))*60;b=(r.b+7)*60;y=g[(g.t>=a)&(g.t<b)]
        if r.ws=='XBT/USD' and not len(y): bad.append((d,r.ws,r.block,'nothing',r.n)) ;continue
        n+=1;j=np.diff(y.id.values);k=np.flatnonzero(j>1)
        for q in k: bad.append((d,r.ws,r.block,str(pd.to_datetime(y.t.values[q],unit='s'))[11:19],str(pd.to_datetime(y.t.values[q+1],unit='s'))[11:19],int(j[q]-1)))
print('windows',n,'with missing numbers',len(bad));print(bad[:40])
m=[b for b in bad if len(b)==6];tot=sum(len(pd.read_parquet(D+f't/{d}.parquet',columns=['t'])) for d in days);print('missing numbers',sum(b[5] for b in m),'of about',tot,'same second',sum(b[5] for b in m if b[3][:8]==b[4][:8]),'largest over 5 s apart',sorted([b for b in m if (pd.Timestamp('2020-01-01 '+b[4])-pd.Timestamp('2020-01-01 '+b[3])).seconds>5],key=lambda b:-b[5])[:12])
json.dump(dict(windows=n,missing=int(sum(b[5] for b in m)),trades=int(tot)),open('../out/holes.json','w'))
