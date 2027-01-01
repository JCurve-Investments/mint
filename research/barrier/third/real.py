"""Test 3, known data 2015-10 to 2025-06: weak evidence. Same sizes as the plan; SPY."""
from joint import *
X=load(); import json
from data import yah
s=yah('SPY','adj'); c=yah('SPY'); tt=table(); u=pd.DataFrame(dict(S=c,r=s.pct_change(),tb=tt.tb.reindex(c.index),b=0.,gap=tt.gap.reindex(c.index))).dropna(); v=u.r.ewm(halflife=20).std()*252**.5; from t1 import hyst
h=pd.Series(hyst((.10/v).clip(upper=1).fillna(0).values),u.index); H=h.shift(1).fillna(0); f=H*(u.r-u.tb)-h.diff().abs().fillna(0)*.0005; F=f.reindex(X.index).fillna(0.)     # fund fee already inside SPY
E=.5*(X.g_btc+X.g_gold)-(1-.5*(X.idle_btc+X.idle_gold))*X.tb; tb=X.tb
W=pd.DataFrame(dict(m=E,f=F)).resample('W-FRI').sum(); print('weekly link MINT-shares %.2f; 2020 on %.2f; Feb-Mar 2020 MINT %.1f%%, share engine %.1f%%'%(W.corr().iloc[0,1],W['2020':].corr().iloc[0,1],100*E['2020-02-20':'2020-03-23'].sum(),100*F['2020-02-20':'2020-03-23'].sum())); print('daily link',round(E.corr(F),2))
sr=lambda x:x.mean(-1)/x.std(-1)*365**.5
def fall(x): w=np.cumprod(1+x,-1); return 100*(1-w/np.maximum(np.maximum.accumulate(w,-1),1)).max(-1)
e,f,b=E.values,F.values,tb.values; J=blocks(np.random.default_rng(7),4000,len(e),len(e),91)
for m,k in((.501,.067),(.468,.118),(.444,.148),(.40,.40)):
    def g(e,f): x=m*e+k*f; return (sr(x)-sr(e))*.52*.127*100                      # points at the swing of fused .52
    x=b+m*e+k*f; lo,hi=0,2
    for _ in range(40):
        q=(lo+hi)/2; lo,hi=(q,hi) if np.log1p(b+q*e).sum()<np.log1p(x).sum() else (lo,q)
    y=b+q*e; qf=max(np.linspace(.2,1,801),key=lambda a:-abs(fall(b+a*e)-fall(x))); yf=b+qf*e; an=lambda x:100*(np.exp(np.log1p(x).sum()*365/len(x))-1)
    yr=lambda x:{int(a):round(float(v),1) for a,v in ((1+pd.Series(x,X.index)).groupby(X.index.year).prod()*100-100).items() if a in(2018,2020,2022)}
    print(f'MINT {m} + shares {k}: gain at equal swing {g(e,f):+.2f} ({g(e[J],f[J]).std():.2f}) points; return {an(x):.1f}, fall {fall(x):.1f}; MINT alone with the same return, size {q:.2f}, fall {fall(y):.1f}; MINT alone at the same fall, size {qf:.2f}, return {an(yf):.1f}; years {yr(x)} against {yr(y)}')
A=lambda e,f:(lambda X:(lambda q,r:q[0]*365/(r.std()*365**.5))(*(lambda q:(q,f-X@q))(np.linalg.lstsq(X,f,rcond=None)[0])))(np.c_[np.ones(len(e)),e]); print('share engine own reward beside MINT %.2f (%.2f)'%(A(e,f),np.std([A(e[j],f[j]) for j in J[:1500]])))
