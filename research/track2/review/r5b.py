from r5 import *
MK=[Mk(rd(m)) for m in FUT]; e=np.arange(0,400)
def G(K): u,g,n,_=link(MK,K,ret=True); z=np.zeros(400);c=np.zeros(400); z[u]=g;c[u]=n; return z,c
A=G(O); Bs=[G(K) for K in NB]; use=np.flatnonzero(A[1]); w=rng.choice(use,(3000,len(use))); f=lambda x:x[0][w].sum(1)/x[1][w].sum(1); d=f(A)-np.mean([f(x) for x in Bs],0); d0=A[0].sum()/A[1].sum()-np.mean([x[0].sum()/x[1].sum() for x in Bs]); print("own minus average of 4 neighbours %.4f (%.4f)"%(d0,d.std()))
s0=[m.sig(O) for m in MK]; print("rank link between the frozen clue and each neighbour clue",[round(np.mean([pd.Series(a).corr(pd.Series(m.sig(K)),method="spearman") for a,m in zip(s0,MK)]),2) for K in NB])
u=[abs(pd.Series(m.d(k)).corr(pd.Series(-(m.lag(k-5)-m.lag(k))/m.v),method="spearman")) for m in MK for k in O]; print("link of the k part with minus... the 5-day move k days ago",round(np.mean(u),2))
for cost in (.0004,0.):
    L={}
    for nm,m in zip(FUT,MK):
        a=sum(np.tanh((m.l-m.lag(k))/(m.v*k**.5)) for k in O); r=pd.Series(np.expm1(np.clip(np.diff(m.l,prepend=m.l[0]),-.25,.25)),m.ix); v=np.sqrt((r**2).ewm(halflife=20,min_periods=20).mean()).shift(1); h=((a>0)*(.1/252**.5/v)).clip(upper=2).shift(2).fillna(0); c=pd.Series(np.where(m.sig(O)<0,.5,1.),m.ix).shift(2).fillna(1.); k=(h*c).sum()/h.sum(); q=lambda x:x*r-x.diff().abs().fillna(0)*cost; L[nm]=(q(h*c)-q(h*k))[250:]
    x=pd.DataFrame(L).mean(axis=1); g=x.groupby((x.index-pd.Timestamp("1970-01-01")).days//91).sum(); print("money, cost",cost,"%.2f (%.2f) %% a year"%(25200*x.mean(),25200*g.std()*len(g)**.5/len(x)))
