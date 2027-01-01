from my import *
from gold_lib import settle
rng=np.random.default_rng(1)
g=ny('xauusd'); o=pd.read_parquet('/tmp/g7/old/raw.parquet'); i=o.index.as_unit('ns'); t=i.tz_localize('Europe/Berlin',ambiguous='NaT',nonexistent='NaT').tz_convert('America/New_York').tz_localize(None); ok=t.notna(); o=o[ok]; o.index=pd.DatetimeIndex(t[ok]).as_unit('ns'); o=o[~o.index.duplicated()].sort_index()
w=settle(o['2009-03-30':'2011-05-06'],'13:30'); x=settle(g,'13:30'); j=w.join(x,rsuffix='n').dropna(); print('overlap 2009-03-30..2011-05-06 corr sig',j.sig.corr(j.sign),'signed pay corr',j.p.corr(j.pn),'z>=2 both',((j.z>=2)&(j.zn>=2)).sum(),(j.z>=2).sum(),(j.zn>=2).sum())
K=[k for k in range(30,24*60,30)]
def mat(d):
    P={};Z={}
    for k in K:
        if k>=1020-0 and k<1110: continue
        v=settle(d,shift('0:00',k)); 
        if v.z.notna().sum()<300: continue
        P[k]=v.p;Z[k]=v.z
    return pd.DataFrame(P),pd.DataFrame(Z)
def maxt(P,Z,F=((0,9e9),(1,9e9),(1.5,9e9),(2,9e9),(2.5,9e9)),n=2000):
    X=[];nm=[]
    for lo,hi in F:
        for k in P: X.append(P[k].where((Z[k]>=lo)&(Z[k]<hi)).values); nm.append((shift('0:00',k),lo))
    X=np.array(X).T; m=~np.isnan(X); X=np.where(m,X,0); N=m.sum(0); S2=(X**2).sum(0)**.5
    t0=X.sum(0)/S2; q=np.array([np.abs(rng.choice([-1,1],len(X))@X/S2).max() for _ in range(n)]); i=nm.index(('13:30',2)); return t0[i],len(nm),(q>=t0[i]).mean(),sorted(zip(t0.round(2),nm),reverse=True)[:5]
Pn,Zn=mat(g); print('new',maxt(Pn,Zn)); print('new, only filter 2',maxt(Pn,Zn,((2,9e9),)))
Po,Zo=mat(o[:'2009-03-13']); c=[k for k in Pn if k in Po]; P=pd.concat([Po[c],Pn[c]]);Z=pd.concat([Zo[c],Zn[c]])
print('both',maxt(P,Z)); print('both only filter 2',maxt(P,Z,((2,9e9),)))
f=P[810][Z[810]>=2]; print('all years 13:30',st(f),'after 2:',f.mean()-2)
# scale by market swing: old vs new, pay in units of sd of 13:00-13:30
for n,p,z in(('old',Po,Zo),('new',Pn,Zn)): a=p[810]; print(n,'sd all days',a.std(),'mean abs sig on z>=2')
