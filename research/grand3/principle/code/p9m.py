# money: wait only in the N pairs with most fills (any depth) in the 7 days before; one slot of $u in each; capital = N x u
import sys; from p9a import load,cl; import pandas as pd,numpy as np
def money(m,N,u=200,d=.05,rank=.03):
    X=load([m]); X=X[X.kind=="real"]; X["day"]=(X.t//86400)-X.t.min()//86400; X["pair"]=X.b+X.q; k=X[X.d==rank]; f=X[X.d==d]; T=0; n=0; net=[]; days=int(X.day.max())+1; daily=[]
    for D in range(7,days):
        c=k[(k.day>=D-7)&(k.day<D)].pair.value_counts().head(N).index; g=f[(f.day==D)&f.pair.isin(c)]; z=(np.minimum(u,.5*g.usd)*g.net/100); T+=z.sum(); n+=len(g); daily.append(z.sum())
    mo=30.4/(days-7); return dict(month=m,N=N,waiting=N*u,fills_month=round(n*mo),usd_month=round(T*mo),pct_of_waiting_month=round(100*T*mo/(N*u),2),worst_day=round(min(daily),1))
if __name__=="__main__":
    for m in sys.argv[1:]:
        for N in (25,50,100): print(money(m,N))
