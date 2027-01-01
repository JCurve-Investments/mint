import re,runpy,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    RR=runpy.run_path('real.py'); import joint2
from joint import *; from data import yah; from second import *
X,E,F,tb,J,sr,fall,blocks_=[RR[k] for k in('X','E','F','tb','J','sr','fall','blocks')]
h=joint2.H.groupby(joint2.H.index.to_period('M')).last(); c=yah('IEF','adj'); H=pd.Series(h.reindex(c.index.to_period('M')).values,c.index).fillna(0); u=H*(c.pct_change()-t.tb.reindex(c.index))-H.diff().abs().fillna(0)*.0005; Gd=u.reindex(X.index).fillna(0)
W=pd.DataFrame(dict(m=E,f=F,g=Gd)).resample('W-FRI').sum(); print('weekly links 2015-25',W.corr().round(2).values.tolist(),'G reward',round(sr(Gd.values),2),'G 2022 %.1f'%(100*Gd['2022'].sum()),'months on',round((H['2015-10':]>0).mean(),2))
e,b=E.values,tb.values; f=.5*F.values+.5*Gd.values
for m,k in((.396,.362),):
    g=lambda e,f:(sr(m*e+k*f)-sr(e))*.52*12.7; x=b+m*e+k*f; an=lambda x:100*(np.exp(np.log1p(x).sum()*365/len(x))-1); lo,hi=0,2
    for _ in range(40):
        q=(lo+hi)/2; lo,hi=(q,hi) if np.log1p(b+q*e).sum()<np.log1p(x).sum() else (lo,q)
    print(f'SECOND {m}/{k}: gain {g(e,f):+.2f} ({g(e[J],f[J]).std():.2f}); return {an(x):.1f} fall {fall(x):.1f}; MINT alone same return size {q:.2f} fall {fall(b+q*e):.1f}; years',{y:(round(float(100*(np.prod(1+x[X.index.year==y])-1)),1),round(float(100*(np.prod(1+(b+q*e)[X.index.year==y])-1)),1)) for y in(2018,2020,2022)})
# G against always held, error of difference; cost doubled
g={};a={}
for cc,ff in SH.items(): g[cc],a[cc],_=G(fred(f'IRLTLT01{cc}M156N'),fred(ff))
w=pd.concat([pd.DataFrame(g).mean(axis=1),pd.DataFrame(a).mean(axis=1)],axis=1).dropna().values; T_=len(w); r=np.random.default_rng(5); i=((r.integers(0,T_,(4000,T_//24+1))[:,:,None]+np.arange(24)).reshape(4000,-1)[:,:T_])%T_; s=lambda z:K*12**.5*(z[...,0].mean(-1)/z[...,0].std(-1)-z[...,1].mean(-1)/z[...,1].std(-1)); print('G minus always, basket %.2f (%.2f)'%(s(w),s(w[i]).std()),'mean country G %.2f'%(K*np.mean([SR(v) for v in g.values()])))
wG=pd.DataFrame(g).mean(axis=1); print('basket swing',round(wG.std()*12**.5/K,3),'worst 12 months %.1f%%'%(100*wG.rolling(12).sum().min()),'worst fall %.1f%%'%(100*(1-np.exp(wG.cumsum()-wG.cumsum().cummax())).max()))
E1,h1=engines(t,leg=True); n=(h1.F1.diff().abs()>0); print('F1 trades a year',round(n['1985':].sum()/40.5,1),'turnover a year',round(h1.F1.diff().abs()['1985':].sum()/40.5,2)); m=E1.F1; print('worst F1 day %.1f%%, worst 20 days %.1f%%, 12 months %.1f%%'%(100*m.min(),100*m.rolling(20).sum().min(),100*m.rolling(252).sum().min()),str(m.idxmin())[:10])
