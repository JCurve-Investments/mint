from main import *
import os
R='/home/user/mint/research/'; b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True); g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True)
ix=pd.date_range('2015-10-01','2025-06-30'); eb=(b.e1-b.tb).reindex(ix).fillna(0); w=(g.e1-g.tb).reindex(ix).fillna(0); M=.5*eb+.5*w; tb=b.tb.reindex(ix).ffill().replace(0,np.nan).combine_first(g.tb.reindex(ix).ffill()).fillna(0)
t=yahoo('TLT'); x=(t.adj.pct_change()); x=x-bill(x.index); p=pos(x.index); hold=(p<3).astype(float); f=(x*hold-.0002*((p==2)|(p==0))); f=f['2002-08':]
pd.DataFrame(dict(rule_TLT_net=f)).round(7).to_csv(H+'daily_TLT_rule.csv'); F=f.reindex(ix).fillna(0)
an=lambda r:100*(np.exp(np.log1p(r).sum()*365/len(r))-1)
fl=lambda r:100*(1-np.cumprod(1+r)/np.maximum.accumulate(np.cumprod(1+r))).max()
sr=lambda r:r.mean(-1)/r.std(-1)*365**.5
r=np.random.default_rng(7); n=len(ix); K=((r.integers(0,n,(3000,n//91+1))[:,:,None]+np.arange(91)).reshape(3000,-1)[:,:n])%n
print('MINT full: %.1f%% a year, fall %.1f'%(an((M+tb).values),fl((M+tb).values)),'link days %.3f'%M.corr(F))
mm=M.resample('ME').sum(); fm=F.resample('ME').sum(); w10=mm.nsmallest(10).index; s=fm.std()*12**.5; c=[np.corrcoef(mm.values[j],fm.values[j])[0,1] for j in (r.integers(0,len(mm),(2000,len(mm))))]
print('link by month %.2f (%.2f); ten worst MINT months: rule %.2f%% = %.2f swings (allowed -.5)'%(mm.corr(fm),np.std(c),100*fm[w10].sum(),fm[w10].sum()/s))
for m,k in((.468,.37),(.385,.48),(.52,.48)):
    a=(m*M+k*F).values; e=M.values; lo,hi=0,2; T=tb.values
    for _ in range(40):
        q=(lo+hi)/2; lo,hi=(q,hi) if an(T+q*e)<an(T+a) else (lo,q)
    sw=.52*e.std()*365**.5*100; gg=(sr(a)-sr(e))*sw; ge=((sr(a[K])-sr(e[K]))*sw).std()
    y=lambda z:{int(u):round(100*float(v),1) for u,v in ((1+pd.Series(z,ix)).groupby(ix.year).prod()-1).items() if u>2015}
    print(f'MINT {m} + TLT rule {k}: {an(T+a):.1f}% fall {fl(T+a):.1f}; MINT alone at same return size {q:.2f}, fall {fl(T+q*e):.1f}; at equal swing {gg:+.2f} ({ge:.2f}) points; years {y(T+a)} against {y(T+q*e)}')
idle=1-.5*(b.held.reindex(ix).ffill()+g.held.reindex(ix).ffill()); h=F!=0
for m in(.52,.468,.385): i=1-m*(1-idle); print('idle money on held days, MINT size',m,'median %.2f, lowest %.2f, share of days under .48: %.0f%%'%(i[h].median(),i[h].min(),100*(i[h]<.48).mean()))
for k,(DOL) in(('$10,000',1e4),('$50,000',5e4)):
    for m in(.37,.48): 
        pay=.31*.0493*m*DOL; print(k,'money in TLT %d: planned %.0f$ a year above bills, 24 orders at $1: %.0f$ -> reward %.2f'%(m*DOL,pay,24,(pay-24)/(.0493*m*DOL)))
d=F[F!=0]; print('worst single held windows real',(100*fm.nsmallest(3)).round(1).to_dict())
