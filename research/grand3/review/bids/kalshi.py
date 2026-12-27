"""Kalshi with the same own engine: hour of day, stale prices (one run for four hours), later buyers, power for six hours a day. All to June 2025."""
import poly as P,numpy as np,pandas as pd,json
z=np.load('/home/user/w/run/r2/review_n/tape_all.npz');g,ts,p,n,y,nd=[z[k] for k in('g','ts','p','n','y','nd')];inv=pd.read_parquet('/home/user/w/run/r2/review_n/inv_all.parquet').t.values
import sys;sys.path.insert(0,'/home/user/w/r/research/grand2/review/ruleN');import engine as E
mk=E.mk().drop_duplicates('ticker').set_index('ticker')
end=np.where(nd>0,nd+18*3600,-1).astype('i8');zero=np.arange(len(g));tk=np.zeros(len(g),'i8');out={}
def fills(LAG=0,DIST=40.):
    f=pd.DataFrame(P.ruleN(g.astype('i8'),ts.astype('f8'),p.astype('f8'),n.astype('f8'),y,zero,tk,end,DIST,LAG,1,5),columns=P.C);t=inv[f.g.astype(int)];f['ticker']=t
    a=mk.reindex(t);v=pd.to_numeric(a.value,errors='coerce').values;f['v']=np.where(np.isnan(v),a.result.map({'yes':1.,'no':0.}).values,v);f['event']=a.event.values if 'event' in a else [x.rsplit('-',1)[0] for x in t]
    f['day']=pd.to_datetime(nd[f.g.astype(int)],unit='s').strftime('%F');b=f.bid/100;f['pnl']=100*(1-f.v)-f.bid-np.where(f.t0>=1743465600,1.75*b*(1-b),0);f['cat']=[E.cat(x) for x in t];return f[f.v.notna()].reset_index(drop=True)
if __name__=='__main__':
    f=fills();f.to_parquet(P.RUN+'k.parquet');P.line('Kalshi all',f);Y=f[f.t0>=1719792000];P.line('Kalshi year',Y);h=(Y.h//3600%24).astype(int)
    s=(Y.vh-Y.v0).values;print('later contracts',s.sum(),P.se(Y.pnl.values,s,Y.event),'top 10 share',np.sort(s)[-10:].sum()/s.sum())
    print('fills by window start hour',h.value_counts().sort_index().to_dict())
    for o in range(4): q=Y[h%4==o];P.line(f'windows starting {o},{o+4}.. UTC',q)
    Q=pd.to_datetime(Y.t0,unit='s').dt.to_period('Q')
    for k,r in Y.groupby(Q): P.line(str(k),r)
    for L in(0,900,900+3600,900+7200,900+10800):
        x=f if L==0 else fills(L);r=x[x.t0>=1719792000];P.line(f'prices {L//60} min old',r)
    print('--- the record as it would run: one list of bids every four hours, prices 15 min old, held four hours')
    H={j:fills(900+3600*j).query('t0>=1719792000') for j in range(4)}
    for o in range(4):
        parts=[H[j][(H[j].h//3600%4).astype(int)==(o+j)%4].assign(j=j) for j in range(4)];x=pd.concat(parts);P.line(f'first window {o}: fresh hour',parts[0]);P.line(f'first window {o}: hours 2 to 4',pd.concat(parts[1:]));P.line(f'first window {o}: all four',x)
        w=x[x.t0>=1743465600];P.line(f'   of which second quarter 2025',w);c=np.minimum(100,.5*x.v0);print('   sd by count of one fill',round(P.se(x.pnl.values,np.ones(len(x)),x.event)[1]*len(x)**.5,1))
