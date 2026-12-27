"""Bad ticks, halts, re-denominations around fills of the registered form."""
from report import *
O={}
for k in 'ab':
    r=get(k);r=r[r.lag==1].reset_index(drop=True);r['net']=net(r,k);J=[];G=[];iso=0;late0=0
    miss=n=0
    for m,q in r.groupby('m'):
        S,Z,t0,a,b=load(k,m);c=Z[:,a:b,3];miss+=np.isnan(c).sum();n+=c.size
        for f in q.itertuples():
            z=Z[f.i];s=z[max(0,f.t-1440):f.x+1,3];s=s[np.isfinite(s)];j=s[1:]/s[:-1]
            if len(j) and (j.max()>3 or j.min()<1/3): J.append((f.sym,str(pd.to_datetime(f.ts,unit='ms')),round(100*f.net,1)))
            w=z[f.t:f.x+1,3]
            if np.isnan(w).any(): G.append((f.sym,str(pd.to_datetime(f.ts,unit='ms')),int(np.isnan(w).sum()),round(100*f.net,1)))
            iso+=(f.g==0) and (z[f.t,3]>f.ref*.97)
    base=ser(r,r.net);x=[(g[0],g[1]) for g in G+J];bad=np.array([(s,str(pd.to_datetime(t,unit='ms'))) in x for s,t in zip(r.sym,r.ts)])
    O[k]=dict(missing_minutes_pct=100*miss/n,jumps=J,gaps=len(G),gap_examples=sorted(G,key=lambda g:-abs(g[3]))[:8],back_to_within_3pct_same_minute=int(iso),fills=len(r),taker_fills=int(r.g.sum()),pts=st(base)['pts'],pts_without_gaps_and_jumps=st(ser(r[~bad],r.net[~bad]))['pts'],pts_without_same_minute_return=None,quiet_minutes_fills=int((r.qv<1000).sum()))
    print(k,json.dumps(O[k],default=float))
json.dump(O,open(OUT+'datacheck.json','w'),indent=1,default=float)
