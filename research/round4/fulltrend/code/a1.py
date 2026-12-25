"""Question 1: rebuild and capital feasibility."""
from base4 import *; O={}
M=world(.03); MR=world('actual'); w0,w2=W(M,ma=False),W(M)
C=pd.read_csv(R0+'final/out/candidates_daily.csv',index_col=0,parse_dates=True)
for nm,w,k in(('refined Best MINT, version 2',w0,0.),('+ 200-day rule, no crash orders',w2,0.),):
    for f,m in(('3%',M),('real',MR)):
        R=go(m,w,crash=k); r=ret(R); O[f'{nm}, {f}']=dict(y2020=rf2(r,m),y2015=rf2(r,m,LG,'2025-06-30'),closed=R.closed.iloc[-1],hours_tbills_under_zero=R.hours_neg.iloc[-1],moves_a_year=R.moves.iloc[-1]/9.95)
d=C['Refined Best MINT']-ret(go(M,w0,crash=0.))[A:Z]; O['check against the old refined series, points a year / largest day']=[36500*d.mean(),100*d.abs().max()]
def free(h): return h.tbills+h.crash+h.dollars.clip(upper=0)
for a,z,t in((A,Z,'2020'),(LG,'2025-06-30','2015')):
    R,h=go(M,w2,crash=0.,hours=True); f=free(h)[a:z+' 23:00']; dm=f.groupby(f.index.floor('D')).min(); O[f'free cash without crash orders, {t}']=dict(mean=100*f.mean(),lowest=100*f.min(),when=str(f.idxmin()),days=len(dm),days_any_hour_under_10=int((dm<.10).sum()),share=100*(dm<.10).mean(),days_under_8=int((dm<.08).sum()),days_under_5=int((dm<.05).sum()),days_under_0=int((dm<0).sum()),q=[100*x for x in np.quantile(f,[.01,.05,.25,.5,.75])],mean_shortfall_when_short=100*float((.10-f[f<.10]).mean()),by_year={int(y):int(v) for y,v in (dm<.10).groupby(dm.index.year).sum().items()})
    G=h.gold[a:z+' 23:00']; O[f'while short, {t}: mean gold, coins, dollars won']=[100*float(x[a:z+' 23:00'][f<.10].mean()) for x in(h.gold,h.coins_ex+h.coins_keep,h.dollars)]
for f,m in(('3%',M),('real',MR)):
    for nm,kw in(('forced tenth (as the old series assumed)',dict(force=1)),('forced tenth, T-bill interest on it',dict(force=1,kint=1.)),('CORRECTED: only free cash, no interest',{}),('corrected, T-bill interest at the exchange',dict(kint=1.)),('corrected, no reserve of 1%',dict(res=0.)),('corrected, reserve 3%',dict(res=.03))):
        R,h=go(m,w2,hours=True,**kw); r=ret(R); H_=h[A:Z+' 23:00']; O[f'{nm}, {f}']=dict(y2020=rf2(r,m),y2022=rf2(r,m,'2022-01-01'),y2015=rf2(r,m,LG,'2025-06-30'),hours_tbills_under_zero=int((H_.tbills<0).sum()),hours_owed_more_than_tbills=int((H_.tbills+H_.dollars.clip(upper=0)<0).sum()),lowest_tbills=100*H_.tbills.min(),mean_crash_dollars=100*H_.crash.mean(),days_with_less_than_a_tenth=int((R.crash/R.E)[A:Z].lt(.09).sum()),days_none=int((R.crash/R.E)[A:Z].lt(.005).sum()),moves_a_year=float((R.moves[Z]-R.moves[A])/5.48),closed=R.closed.iloc[-1])
R=go(M,w2); KS=(R.crash/R.E)[A:Z]; full_=10*(KC[A:Z]); O['crash income kept by the corrected form, share']=float((KS*kd0[A:Z]).sum()/(.1*kd0[A:Z]).sum()); O['crash income, points a year: full tenth, corrected']=[36500*.1*kd0[A:Z].mean(),36500*float((KS*kd0[A:Z]).mean())]; O['T-bill interest given up on it, points a year']=36500*float((KS*TB[A:Z]).mean())
O['old published series']=rf2(C['Full trend + crash orders'],M); O['200-day days in window']=len(KS)
save4('a1',O); [print(k,clean(v)) for k,v in O.items()]
