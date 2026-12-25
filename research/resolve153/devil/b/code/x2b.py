"""After looking: the fall rule on all unused perpetuals together (team's 60 + my 60), with the 2017-19 spot coins, and as a 20% book beside MINT."""
import sys;sys.path.insert(0,'/home/user/mint/research/resolve153');sys.path.insert(0,'/home/user/mint/research/resolve153/devil/b/code')
import numpy as np,pandas as pd,res
sys.argv=['x','none'];src=open('/home/user/mint/research/resolve153/devil/b/code/x123.py').read().replace('globals()[sys.argv[1]]()','');exec(src)
def trades(f):
    d=pd.read_parquet(f);L=[]
    for s,g in d.groupby('s'):
        g=g.drop_duplicates('t').sort_values('t');i=g.t.values//15;i0=i[0];c=np.full(i[-1]-i0+1,np.nan);c[i-i0]=g.c.values.astype(float);cf=pd.Series(c).ffill(limit=192).values;r=np.full(len(c),np.nan);r[1:]=np.diff(np.log(c));u=np.sqrt(pd.Series(r*r).rolling(672,min_periods=538).mean().shift(1)).values;free=0
        for j in np.flatnonzero(np.nan_to_num(-r/u)>5):
            if j<free or j+97>=len(c):continue
            free=j+97;p,e=c[j+1],cf[j+97]
            if np.isfinite(p) and np.isfinite(e):L.append((s,i0+j,100*(e/p-1)))
    return pd.DataFrame(L,columns='s i g'.split())
A=trades(f'{R}/r153_micro/f15_spot.parquet');B=trades(f'{R}/r153_micro/f15_perp.parquet');C=trades(f'{R}/r153_devilb/k15x.parquet');K=trades(f'{R}/r153_micro/k15.parquet')
f=lambda E:(wk(E.g-.3,E.i//672),'x2',wk(E.g-.6,E.i//672)['v'])
for nm,E in (('spot 2017-19',A),('team perps B',B),('my perps',C),('B + mine',pd.concat([B,C])),('all unused A+B+mine',pd.concat([A,B,C])),('found on C40',K)):print(nm,f(E))
T=pd.concat([B,C]);wkm=(T.g-.3).groupby(T.i//672).mean();print('each week one vote',round(wkm.mean(),3),round(wkm.std()/len(wkm)**.5,3),len(wkm))
# money: a tenth of the book a trade, at most ten open, first come first served; result booked on the day of exit
def money(nm,T,cap=10):
    T=T.sort_values(['i','s']);op=[];k=[]
    for i in T.i.values:
        op=[o for o in op if o>i];ok=len(op)<cap;k.append(ok)
        if ok:op.append(i+97)
    T=T[k];d=pd.to_datetime((T.i+97)*900,unit='s').dt.floor('D');ix=pd.date_range(d.min(),'2025-06-30');o=[((T.g-c)/100/cap).groupby(d).sum().reindex(ix).fillna(0) for c in (0,.3,.6)]
    j=res.judge(*o);print('book beside MINT',nm,'trades',len(T),{q:round(j[q],2) for q in ('eq_pp','se','lo','hi','gross_pp','x2cost_pp','without_best_year_pp')},j['by_year'],{q:round(v,2) for q,v in j['own'].items()},'link',round(j['link_with_mint'],2),flush=True);return j
for nm,T in (('team perps B',B),('mine',C),('B + mine',pd.concat([B,C])),('all unused A+B+mine',pd.concat([A,B,C])),('C40',K)):money(nm,T)
money('B + mine, cap 5',pd.concat([B,C]),5);money('B + mine, cap 20',pd.concat([B,C]),20)
