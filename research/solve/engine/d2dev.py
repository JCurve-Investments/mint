"""Design 2, development only (opened markets): every calendar rule for three classes, against moved dates."""
import numpy as np,pandas as pd,json,itertools,sys
H='/home/user/mint/research/solve/engine/'
tb=pd.read_csv('/tmp/third_raw/f_DTB3.csv',index_col=0,parse_dates=True,na_values='.').DTB3.ffill()/100
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); y=y[y.date<'2025-07-01']
def y1(n): d=pd.read_csv('/tmp/solve_eng/open/'+n+'.csv',index_col=0,parse_dates=True); return d.adj
SP=y1('SPY')
SH='^AEX ^AXJO ^BSESN ^BVSP ^FCHI ^FTSE ^GDAXI ^GSPC ^GSPTSE ^HSI ^IBEX ^JKSE ^KLSE ^KS11 ^MXX ^N225 ^NZ50 ^SSMI ^STI ^STOXX50E ^TWII'.split()
FX={'6A=F':1,'6B=F':1,'6C=F':1,'6E=F':1,'6J=F':1,'6M=F':1,'6N=F':1,'6S=F':1,'USDNOK=X':-1,'USDSEK=X':-1,'USDZAR=X':-1,'USDSGD=X':-1}
def ser(n): d=y[y.m==n].set_index('date'); return d.adj
MK={'bonds':{n:y1(n) for n in('TLT','IEF')},'shares':{n:ser(n)['2000':] for n in SH},'fx':{n:(ser(n) if s>0 else 1/ser(n))['2002':] for n,s in FX.items()}}
COST=dict(bonds=.0004,shares=.0006,fx=.0004)
def prep(p,cls):
    p=p[p>0]; p=p[~p.index.duplicated()]; r=p.pct_change().fillna(0); r=r.where(r.abs()<.2,0)
    x=r-(tb.reindex(p.index,method='ffill')*p.index.to_series().diff().dt.days.fillna(0)/365 if cls!='fx' else 0)
    return r,x/(x.rolling(60,min_periods=40).std().shift(2).clip(lower=1e-4)),x.rolling(60,min_periods=40).std().shift(2).clip(lower=1e-4)
def anchors(ix):
    """position of last session of each finished month; of quarter; of third Friday (or the session before)."""
    m=ix.year*12+ix.month; last=np.flatnonzero(np.diff(m)!=0); q=last[np.isin(ix.month[last],(3,6,9,12))]
    tf=[]
    for a in pd.period_range(ix[0],ix[-1],freq='M')[1:-1]:
        d=a.to_timestamp(); d=d+pd.Timedelta(days=(4-d.weekday())%7+14); k=ix.searchsorted(d,side='right')-1
        if k>0 and (d-ix[k]).days<4: tf.append(k)
    return dict(month=last,quarter=q,friday=np.array(tf))
COND=('none','own_follow','own_reverse','us_follow','us_reverse')
def block(p,cls,move=None,rng=None):
    """net standardised return per event for all (anchor,start,len,cond); long side. returns dict anchor -> (dates, array[event,start,len,cond], costs)"""
    r,z,v=prep(p,cls); ix=p[p>0].index; ix=ix[~ix.duplicated()]; cz=np.concatenate([[0],np.cumsum(z.fillna(0).values)]); c=np.cumprod(1+r.values); s=SP.reindex(ix,method='ffill').values; O={}
    for a,pos in anchors(ix).items():
        if rng is not None: pos=pos+rng.integers(-10,11,len(pos))
        pos=pos[(pos>70)&(pos<len(ix)-14)]; L=[]
        for st in range(-8,5):
            b=pos+st                       # first day held; decision at close of b-1
            for ln in range(1,9):
                g=cz[b+ln]-cz[b]           # sum of standardised days b..b+ln-1
                L.append(g)
        g=np.array(L).T.reshape(len(pos),13,8)
        C=[]
        for st in range(-8,5):
            k=pos+st-1                     # last close known
            mm=ix.year.values*12+ix.month.values; f=np.searchsorted(mm,mm[k])-1 # last session of earlier month
            f=np.where(k-f<5,np.maximum(f-21,0),f)   # too early in a month: use a full month back
            C.append((np.sign(c[k]/c[f]-1),np.sign(np.nan_to_num(s[k]/s[f]-1))))
        C=np.array(C) # start,2,event
        w=np.stack([np.ones_like(C[:,0]),C[:,0],-C[:,0],C[:,1],-C[:,1]],-1).transpose(1,0,2) # event,start,cond
        cost=COST[cls]/np.nan_to_num(v.values[pos],nan=1)
        O[a]=(ix[pos],g[:,:,:,None]*w[:,:,None,:],cost)
    return O
def book(cls,rng=None):
    B={n:block(p,cls,rng=rng) for n,p in MK[cls].items()}; F={}
    for a in('month','quarter','friday'):
        ev=sorted(set().union(*[set(B[n][a][0].to_period('M')) for n in B])); E={e:i for i,e in enumerate(ev)}
        for side in(1,-1):
            S=np.zeros((len(ev),13,8,5)); k=np.zeros((len(ev),1,1,1))
            for n in B:
                d,g,co=B[n][a]; i=[E[e] for e in d.to_period('M')]; np.add.at(S,i,side*g-co[:,None,None,None]); np.add.at(k,i,1)
            F[a,side]=(ev,S/k)
    return F
def fit(ev,S):
    yr=12 if len(ev)>150 else 4; h=len(ev)//2; q=lambda x:x.mean(0)/x.std(0)*yr**.5; a,b=q(S[:h]),q(S[h:]); return (a+b)/2-abs(a-b)/2-np.array([0,.05,.05,.05,.05]),a,b
def best(F):
    L=[]
    for (a,s),(ev,S) in F.items():
        f,x,yy=fit(ev,S); i=np.unravel_index(np.argsort(-f,axis=None)[:3],f.shape)
        L+=[(f[j],a,s,j[0]-8,j[1]+1,COND[j[2]],x[j],yy[j]) for j in zip(*i)]
    return sorted(L,key=lambda t:-t[0])
if __name__=='__main__':
    O={}
    for cls in MK:
        b=best(book(cls)); print(cls,len(MK[cls]))
        for t in b[:5]: print('   fitness %.2f %s side %+d first day %+d length %d cond %s halves %.2f %.2f'%t)
        r=np.random.default_rng(3); Z=[best(book(cls,rng=r))[0][0] for _ in range(200 if cls=='bonds' else 60)]
        print('   null best: mean %.2f 95%% %.2f; share of null at or above %.3f'%(np.mean(Z),np.quantile(Z,.95),np.mean(np.array(Z)>=b[0][0]))); O[cls]=dict(rule=[x if isinstance(x,str) else float(x) for x in b[0]],p=float(np.mean(np.array(Z)>=b[0][0])))
    json.dump(O,open(H+'frozen2.json','w'),indent=1)
