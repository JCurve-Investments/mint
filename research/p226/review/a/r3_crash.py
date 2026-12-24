from own import *
a=pd.read_csv("/tmp/work/early/old/hyb/h1_crash_btc.csv",parse_dates=["date"]); a=a[(a.model=="H1_crowd")&(a.date<END)]; p=a.set_index("date").p_crash_10d.dropna()
r=px().btc; lo=np.log(p/(1-p)).diff()
print("which day's return does the change of the odds dated d answer to?")
for k in range(-2,4): print("  return of d-%d:"%k, "rank link with |r|",round(lo.corr(r.shift(k).abs().reindex(lo.index),method="spearman"),3),"with r",round(lo.corr(r.shift(k).reindex(lo.index),method="spearman"),3))
M=mint().best; s=p.index[0]
pb=p.expanding(60).mean(); m=((1-p)/(1-pb)).clip(upper=1).dropna(); s=m.index[0]
for lag in (0,1,2):
    n=mult(mb=m.shift(lag).fillna(1)); v=show(f"HYBD-CRASH, odds dated d act on profit d+{lag}",M[s:],n[s:]); print("     B=8000 other seed, range:",[round(x,3) for x in boot(M[s:],n[s:],B=6000,seed=5)], "blocks 30/180:",[[round(x,3) for x in boot(M[s:],n[s:],L=L,B=3000,seed=5)] for L in (30,180)])
n=mult(mb=m); hb=mint().hb[s:]; mm=m.reindex(hb.index); on=hb>0; c=float(mm[on].mean()); t=mult(mb=pd.Series(c,M.index).where(M.index>=s,1.)); show("  over same-exposure twin",t[s:],n[s:])
