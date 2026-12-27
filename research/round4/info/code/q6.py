"""Question 6: does a quick refill of the order book say that a shock is over? usage: q6.py"""
from ev import *
import q1
from q1 import slope,money
O=q1.O;O.clear()
def depth(s):
    d=pd.read_parquet(D+f'dep/{s}.parquet');d=d[~d.index.duplicated()].sort_index();assert d.index.max()*300<END*3600;return d
def feat(e):
    F=[]
    for s,g in e.groupby('s'):
        d=depth(s).reindex(np.arange(int(g.t.min())*12-400,int(g.t.max())*12+400));v=d.values;t0=int(d.index[0]);cs=np.vstack([np.zeros(6),np.nancumsum(v,0)]);cn=np.vstack([np.zeros(6),np.isfinite(v).cumsum(0)]);av=lambda a,b:(lambda n:np.where(n>=(b-a)[0]*.5,(cs[b]-cs[a])/np.maximum(n,1),np.nan))(cn[b]-cn[a])
        k=(g.t.values*12-t0).astype(int);pre=av(k-288,k);dur=av(k,k+12);p={}
        for nm,a,b in(('r',20,22),('r0',12,14),('r3',46,48)): p[nm]=av(k+a,k+b)/pre
        q=g.copy();q['b2']=p['r'][:,1];q['b5']=p['r'][:,0];q['a2']=p['r'][:,4];q['b2_early']=p['r0'][:,1];q['b2_3h']=p['r3'][:,1];q['in2']=(dur/pre)[:,1];q['pre']=np.log(pre[:,0])
        for m in range(13): q[f'path{m}']=(av(k+12+4*m,k+16+4*m)/pre)[:,1]
        F.append(q)
    return pd.concat(F).sort_values('t').reset_index(drop=True)
if __name__=='__main__':
    S=[s for s in UNI['depth'] if os.path.exists(D+f'dep/{s}.parquet')];ob=q1.basex;W=panel(S+['BTCUSDT']);C=np.log(W['c'])
    q1.basex=lambda e:np.c_[ob(e),rk(e.since/e.sd),rk(e.pre-e.lvol)]
    for nm,dl,h in(('main',1,24),('4 hours',1,4),('72 hours',1,72)):
        e=events(S,dl,h);e=e[e.t>=pd.Timestamp('2023-01-03').value//3600e9].reset_index(drop=True);e=feat(e);i=C.index.get_indexer(e.t);j=C.columns.get_indexer(e.s);e['since']=C.values[np.minimum(i+1,len(C)-1),j]-C.values[i,j];slope(e,e.b2,'y',tag=nm)
        if nm=='main':
            O['events']=dict(n=len(e),coins=e.s.nunique(),usable=int(e.b2.notna().sum()));print(O['events'])
            for a,b in(('b5','bids within 5%'),('a2','asks within 2%'),('b2_early','first 10 minutes after'),('in2','during the fall')): slope(e,e[a],'y',tag=b)
            slope(e,e.b2,'y',False,'main, no baseline');slope(e,e.b2,'yraw',tag='raw return');slope(e,e.b2,'big',tag='chance of big loss');slope(e,e.b2-e.a2,'y',tag='bids less asks')
            v=events(S,1,24);e['rv']=np.nan;R=C.diff().values;ii=C.index.get_indexer(e.t);e['rv']=[np.nansum(R[a+2:a+26,b]**2)**.5 for a,b in zip(ii,j)];e['rv']=np.log(e.rv.clip(lower=1e-4)/e.sd/24**.5);slope(e,e.b2,'rv',tag='movement of the next 24 hours')
            for y in(2023,2024,2025): m=pd.to_datetime(e.t*3600,unit='s').dt.year==y;slope(e[m],e.b2,'y',tag=f'main {y}')
            money(e,e.b2,'money');money(e,e.b5,'money, 5% band')
            P=e[[f'path{m}' for m in range(13)]].median();O['median bids within 2%, share of the day before']=dict(during=float(e.in2.median()),**{f'min {20*m}-{20*m+20} after':float(P.iloc[m]) for m in range(13)});print(O['median bids within 2%, share of the day before'])
            rs=np.random.default_rng(2);z=[slope(e,pd.Series(rs.permutation(e.b2.values),e.index),'y')['t'] for _ in range(100)];O['checks']=dict(shuffled_sd_t=float(np.std(z)))
    O['p']=sf(O['main']['t']);save('q6.json',O);print(O['p'],O['checks'])
