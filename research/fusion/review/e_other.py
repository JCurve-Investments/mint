"""D2's two rule changes on markets not used: own book. Daily closes to June 2025; difference in Sharpe times 10% swing = points a year at equal swing of 10%"""
import numpy as np,pandas as pd
from numba import njit
from c_blocks import blocks
END='2025-07-01'
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<END)&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]
C=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); C.index=pd.to_datetime(C.index); C=C[C.index<END]; mk={}
for c in C:
    if c not in('BTC','BTCUSDT'):
        s=C[c].dropna()
        if len(s)>400: mk[c]=(s,365.,.40,'coins')
for m,g in Y.groupby('m'):
    s=g.set_index('date').adj; s=s[s>0].dropna().sort_index(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk[m]=(s,252.,.12,'others')
@njit(cache=True)
def book(p,v,avg,L,tgt,ppy,one,gentle):
    n=len(p); H=np.zeros(n); size=0.; val=top=1.; wb=wl=False
    for i in range(n):
        if i: val*=1+size*max(min(p[i]/p[i-1]-1,3.),-.95); top=max(top,val)
        b=val<.85*top; l=p[i]<avg[i]; w=0.
        if i>=L and p[i]>p[i-L] and v[i]>0:
            s=min((p[i]/p[i-L]-1)/(v[i]*L**.5),1.); g=(1+s)/2 if gentle else 1.; z=(.5 if b else 1.)*(.5 if l else 1.); w=min(min(tgt/(v[i]*ppy**.5),1.)*(min(g,z) if one else g*z),.85)
        if w==0 or size==0 or abs(w-size)>.2 or b!=wb or l!=wl: size=w
        wb=b; wl=l; H[i]=size
    return H
def swing(p): r=np.clip(np.r_[np.nan,p[1:]/p[:-1]-1],-.95,3); x=pd.Series(r**2).ewm(alpha=1-.5**(1/20),adjust=False).mean().values**.5; return x
L5=(20,25,30,35,40); F={'X0':((30,),0,0),'X1':((30,),0,1),'L5':(L5,0,1),'NS':((30,),1,1),'D2':(L5,1,1)}|{f'x1 {l}':((l,),0,1) for l in(20,25,35,40)}
A={k:{} for k in F}; SW={}
for m,(s,ppy,tgt,kind) in mk.items():
    p=s.values.astype(float); v=swing(p); avg=pd.Series(p).rolling(200).mean().values; x=np.r_[0,np.clip(p[1:]/p[:-1]-1,-.95,3)]; y={}
    for k,(Ls,one,g) in F.items():
        H=np.mean([book(p,v,avg,L,tgt,ppy,bool(one),bool(g)) for L in Ls],0); h=np.r_[0,H[:-1]]; y[k]=pd.Series(h*x-np.r_[0,np.abs(np.diff(H))]*(.0008+.02*np.nan_to_num(v,nan=.04)),s.index)
    if min(q.std() for q in y.values())>0:
        for k in F: A[k][m]=y[k]/y[k].std()
O=[]
for kind,ppy in(('coins',365),('others',252)):
    ms=[m for m in A['X1'] if mk[m][3]==kind]; f={k:pd.DataFrame({m:A[k][m] for m in ms}) for k in F}; n=len(ms); fam=Y.drop_duplicates('m').set_index('m').kind
    for a,b in(('L5','X1'),('NS','X1'),('D2','X1'),('D2','X0'),('D2','NS'),('X1','X0'),('L5','x1 20'),('L5','x1 25'),('L5','x1 35'),('L5','x1 40')):
        D=f[a]-f[b]; d=D.mean(axis=1).dropna(); e=np.sqrt(D.notna().sum(axis=1)); z=d.values[blocks(len(d),1500,91,4)].mean(1)*ppy**.5; per=D.mean()*ppy**.5
        O.append(dict(kind=kind,n=n,test=f'{a} less {b}',points_at_10=10*d.mean()*ppy**.5,err=10*z.std(),by_market=10*per.mean(),median=10*per.median(),share_up=(per>0).mean()))
        if kind=='others' and (a,b)==('D2','X1'): print((10*per).groupby(fam.reindex(per.index)).agg(['size','mean','median']).round(2).to_string())
        if kind=='coins' and (a,b) in(('D2','X1'),('L5','X1'),('NS','X1')): print(a,(10*per).round(2).to_dict())
    print(kind,'mean Sharpe',{k:round(float((f[k].mean()*ppy**.5).mean()),3) for k in F})
O=pd.DataFrame(O); O.to_csv('other_markets.csv',index=False,float_format='%.3f'); print(O.round(2).to_string())
