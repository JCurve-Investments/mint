"""Reviewer: tables of d.py; real past with cash, shares and crash orders against Bitcoin."""
from d import *
pd.set_option('display.width',220,'display.max_columns',40)
for kind in('own','exam'):
    try: D=pd.read_pickle(f'/tmp/pg_revc_d_{kind}.pkl')
    except FileNotFoundError: continue
    g=D.groupby(['name','family'],sort=False); se=lambda z:(z.groupby(level=0).var()/z.groupby(level=0).size())
    W=D.groupby(['name','family','world'],sort=False).eq.agg(['mean','sem']); E=W['mean'].groupby(level=[0,1],sort=False).mean().unstack(); S=W['sem'].groupby(level=[0,1],sort=False).apply(lambda s:(s**2).sum()**.5/len(s)).unstack()
    print('\n##',kind,'gain at equal swing (error)\n',(E.round(2).astype(str)+' ('+S.round(2).astype(str)+')').to_string())
    P=D.pivot(index=['family','world','h'],columns='name',values='eq'); I=pd.DataFrame({v:P[v+' shield']-P[v+' F1']-P[v+' C2'] for v in '346'}); print('shield - F1 - C2\n',I.groupby(level=0).agg(['mean','sem']).round(3).to_string())
    for z in('ret','fall','es','noloan','use','gold','gshare'): print(z,'\n',getattr(g[z],'median' if z=='fall' else 'mean')().unstack().round(2).to_string())
    print('least cash % (median / worst)\n',pd.concat([g.cash.median().unstack().round(1),g.cash.min().unstack().round(1)],axis=1).to_string())
import eng
calendar(RD); run.DT=len(RD); rules.DT=len(RD); X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None); M=REAL
for a in('2015-10-01','2020-01-01'):
    on=(RD>=pd.Timestamp(a))&(RD<=pd.Timestamp('2025-06-26')); ir=M.ir[on]; c={}; o=[]
    for nm,(v,s) in N.items():
        r,w,e=one2(M,X0,v,s,c); I=rules._in2(M,X0,VER[v]|s,c); y=r[on]; b=50*w[on]; gg=50*np.minimum(I.wg[:len(on)][on],9); cr=(100*VER[v].get('crash',.1) if v!='2' else 0.)*(0 if 0 else 1); d=dict(name=nm,ret=cagr(y),fall=fall(y),swing=100*y.std()*365**.5,btc=b.mean(),gold=gg.mean(),gold_share=100*gg.mean()/max(b.mean()+gg.mean(),1e-9),crash_vs_btc=cr/max(b.mean(),1e-9),days_crash_over_btc=100*(b<cr).mean(),days_gold_over_btc=100*(gg>b).mean())
        L=None
        if v!='3': LAST.clear(); one2(M,X0,v,s,c); L=LAST['L']; q=np.flatnonzero(on); T=L[q]; d['cash_min']=100*((T[:,CQ]+np.minimum(T[:,CD],0))/T[:,CI]).min(); d['short_cash']=T[-1,G_COL['short_cash']]-T[0,G_COL['short_cash']]
        o.append(d)
    print('\nREAL since',a,'\n',pd.DataFrame(o).round(2).to_string())
