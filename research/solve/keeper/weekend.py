"""Step 3, real days. Run only after the cost is sealed."""
import io,contextlib,sys; sys.path.insert(0,"/home/user/mint/research/solve/keeper")
with contextlib.redirect_stdout(io.StringIO()): from cost import *
# weekends and nights held, real days
E_=pd.DataFrame(dict(p=p,h=run(p,nyse,before,vol,ir,.0005,.02,.0025,.02)[1]),H); s=E_[nyse].copy(); s['day']=nd[nyse]; s['gap']=s.day.diff().dt.days; s['mv']=s.p.pct_change(); s['held']=s.h.shift(-0)
s['loss']=50*s.h.shift(1)*s.mv; s=s['2015-10-01':]; wk=s[s.gap>=3]; print('closed stretches of 3 days or more:',len(wk),'worst market moves while held',wk[wk.held>0].mv.nsmallest(5).mul(100).round(1).to_dict(),'\nworst losses of the account, points',wk.loss.nsmallest(5).round(2).to_dict(),'\none-day stretches worst',s[s.gap<3].loss.nsmallest(3).round(2).to_dict())
# the exchange form over the same stretches
e6=pd.Series(run(p,six,now,V[j],ir,.0008,.02,0.,.02)[0],H); f6=pd.Series(run(p,nyse,before,vol,ir,.0005,.02,.0025,.02)[0],H)
t=wk.index; i0=s.index[s.index.get_indexer(t)-1]; ee=50*(e6[t].values/e6[i0].values-1); ff=50*(f6[t].values/f6[i0].values-1); k=np.argsort(ff)[:8]; print('same stretches, fund / exchange',[(str(t[i].date()),round(ff[i],2),round(ee[i],2)) for i in k]); print('stretches: fund less exchange sum a year %.2f'%((ff-ee).sum()/9.74),' other days %.2f'%(50*365*(F[0]-e).mean()-(ff-ee).sum()/9.74))
# whole MINT: falls on real days
gg=g.e1.reindex(e.index); gg=gg.where(gg.notna(),0)
for a in('2015','2020','2022'):
    for n,x in(('exchange',e),('fund',F[0])):
        r=(.5*x+.5*gg)[a:]; u=(1+r).cumprod(); dd_=1-u/np.maximum(u.cummax(),1); yr=(1+r).groupby(r.index.year).prod()-1; print(a,f'{n:9s} MINT return {100*(u.iloc[-1]**(365/len(r))-1):.1f} fall {100*dd_.max():.1f} worst day {100*r.min():.1f} worst 5 days {100*((1+r).rolling(5).apply(np.prod,raw=True)-1).min():.1f} losing years',[y for y,v in yr.items() if v<0])
