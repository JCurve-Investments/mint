"""Does a stronger 30-day rise pay more per unit of swing? Real Bitcoin, ten coins, 419 markets, the training markets and the hidden bank. Next day's move / day swing, by strength z = 30-day move / usual 30-day swing"""
from rules2 import *; import transfer2 as T2
B=[0,.25,.5,1,1.5,9]
def bins(p):
    p=np.asarray(p,float); v=eng.evol(p); z=np.full(len(p),np.nan); z[30:]=(p[30:]/p[:-30]-1)/(v[30:]*30**.5); y=np.r_[p[1:]/p[:-1]-1,np.nan]/v; ok=np.isfinite(z)&np.isfinite(y)&(np.arange(len(p))>60); return z[ok],np.clip(y[ok],-8,8)
def row(n,Z,k=1):
    z=np.concatenate([a for a,_ in Z]); y=np.concatenate([b for _,b in Z]); o={'market':n}
    for a,b in zip(B[:-1],B[1:]): q=(z>a)&(z<=b); o[f'{a}-{b}']=f'{100*y[q].mean():.1f} ({100*y[q].std()/q.sum()**.5*k**.5:.1f})'
    q=(z>0)&(z<=1); w=z>1; o['strong less weak']=round(100*(y[w].mean()-y[q].mean()),1); return o
calendar(RD); p=pd.Series(REAL.p[::24][:-1],RD); R=[row('Bitcoin Oct 2015-Jun 2025',[bins(p[p.index>='2015-08-01'])]),row('Bitcoin since 2020',[bins(p[p.index>='2019-11-01'])])]
for kind,l in(('coins','ten other coins'),('others','419 other markets')): R.append(row(l+' (errors too small: they move together)',[bins(s.values) for s,_,_,k in T2.mk.values() if k==kind]))
calendar(CAL); import bank
for b in('train','exam'):
    L,mk,fam=bank.get(b); G={}
    for w in L:
        for h in range(24): M,x=mk(w,h); G.setdefault(fam(w),[]).append(bins(M.p[::24][S0-60:]))
    for f in G: R.append(row(b+': '+f,G[f]))
D=pd.DataFrame(R); pd.set_option('display.width',230,'display.max_columns',20,'display.max_colwidth',60); print(D.to_string()); D.to_csv('out/strength.csv',index=False)
