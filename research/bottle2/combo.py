"""cheaper gold inside the whole MINT. Bitcoin half's idle dollars at the exchange pay for the token in the evening; the fund's sale money replaces them a day later. The two halves are levelled at the start only for reading: gains are additive on half weight."""
import os,sys; os.chdir('/home/user/mint/research/bottle2/review'); sys.path.insert(0,'.'); from s2rev import *
B=pd.read_csv('../base_btc.csv',index_col=0,parse_dates=True); Gd=pd.read_csv('../base_gold.csv',index_col=0,parse_dates=True)
def fall(x): e=np.r_[1,np.cumprod(1+x)]; return 100*(1-e/np.maximum.accumulate(e)).max()
def st(x): return 100*np.expm1(np.log1p(x).mean()*365),fall(x)
cal=B.index[(B.index>='2020-10-12')&(B.index<='2025-06-26')]; e1b=B.e1.reindex(cal); e1g=Gd.e1.reindex(cal).fillna(0); base=.5*e1b+.5*e1g
print('MINT halves Oct 2020 to Jun 2025: return %.2f, fall %.2f'%st(base))
for ex,fee in(('bin',.001),('bin',.0015),('bin',.0025),('kr',.0025),('kr',.004)):
    O=load(ex); x=signal(O); O2=O.copy(); r,s,tr,_=run(O,x,fee=fee,fund=.0005)
    idle=(.5*(1-B.held.reindex(O.index).ffill())).clip(0); need=.5*tr.w; av=np.array([idle.iloc[i]+.5*(1-O.held.iloc[i]) for i in tr.i]); k=np.minimum(need,.9*av)/need
    # scale each trade by the money ready that evening
    g=r.copy()*0
    for (i,o),kk in zip(tr[['i','out']].values.astype(int),k): a,b=O.index[i],O.index[o]; g.loc[a:b]=r.loc[a:b]*kk
    q=g.reindex(cal).fillna(0)*.5; full=r.reindex(cal).fillna(0)*.5; m=q.groupby(q.index.to_period('M')).sum(); n=base+q; a=st(base); b=st(n)
    print(f'{ex} fee {100*fee:.2f}%: money ready for {100*k.mean():.0f}% of the need (least {100*k.min():.0f}%), gain on MINT {36500*q.mean():+.2f} ({1200*m.std()/len(m)**.5:.2f}) | MINT {a[0]:.1f}/{a[1]:.2f} -> {b[0]:.1f}/{b[1]:.2f} | link with MINT {np.corrcoef(q,base)[0,1]:+.2f}',end=' | ')
    L=pd.DataFrame({'b_'+c:B[c].reindex(cal) for c in('sideways','false','rally_decline')}|{'g_'+c:Gd[c].reindex(cal).ffill() for c in('sideways','false','rally_decline')}).fillna(False).astype(bool); print({c:round(36500*q[L[c]].mean(),2) for c in L},'MINT losing quarters',round(36500*q[base.groupby(cal.to_period('Q')).transform('sum')<0].mean(),2))
    if ex=='bin' and fee==.001: q.to_csv('../cheaper_gold_daily.csv')
# conditions table for MINT itself
for a,X,y in(('btc',B,365),('gold',Gd,252)): print(a,{c:(round(100*y*np.log1p(X.e1[X[c].astype(bool)]).mean(),1),round(100*X[c].mean())) for c in('sideways','false','rally_decline')})
# expected after shrinkage: count failure and halving
