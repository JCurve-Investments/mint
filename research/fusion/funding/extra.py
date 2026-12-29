from lib import *
w5,w0=win('2015-10-01'),win('2020-01-01')
for a2 in(0,1):
    I=targets(M,a2); y,W,G=funds(M,I,a2); z=funds(M,I,a2,x=X0|dict(mult=0.))[0]; print('funds: costs+fees a year',a2,[round(cagr(z[w])-cagr(y[w]),2) for w in(w5,w0)],'coin fund fee',[round(W[w].mean()*.25,3) for w in(w5,w0)],'free of costs',[round(cagr(z[w]),2) for w in(w5,w0)]); 
    p0=plain(M,I,mult=0.)[0]; print('plain free of costs',[round(cagr(p0[w]),2) for w in(w5,w0)],'fee .25/.40% plain coins',[[round(cagr(plain(M,I,fee=f)[0][w]),2) for w in(w5,w0)] for f in(.0005,.0025,.004)])
# broker frozen for half a year: nothing at the broker can be traded
I=targets(M); h0,L0,_=hedge(M,I); fu,W,G=funds(M,I); a=nyix(len(M.p))[1]; f=M.p[a]; pg=I.pg; s=np.flatnonzero((RD>='2016-01-01')&(RD<='2024-06-01')); S=s[np.linspace(0,len(s)-1,50).astype(int)]; o=[]
c=lambda x:np.prod(1+x)
for d in S:
    e=d+182; h=hedge(M,I,fa=24*d,fb=24*e)[0]; x=(W[d]*f[e-1]/f[d-1]+G[d]*pg[e-1]/pg[d-1]+(1-W[d]-G[d])*c(M.ir[d:e])); A=100*(c(h[d:e])/c(h0[d:e])-1); B=100*(x/c(fu[d:e])-1); lo=(W[d]*f[d-1:e]/f[d-1]+G[d]*pg[d-1:e]/pg[d-1]+1-W[d]-G[d]); o.append((A,B,(A+B)/2,100*(lo.min()-1)))
o=np.array(o); print('broker frozen 182 days, against the same without: mean, worst: Full Trend, Funds, Two homes',o.mean(0)[:3].round(1),o.min(0)[:3].round(1),'worst fall of frozen Funds account from its first day',o[:,3].min().round(1))
# worse funding right when short, year by year
q=hedge(M,I,fund=REALF)[2]; Y=pd.DataFrame(dict(f=REALF*100,b=M.ir*36500,s=q.q0.values*100,r=(q.fund_recv+q.fund_paid).values*36500),RD); Y['fs']=Y.f*Y.s; g=Y[Y.index>='2019-09-10'].groupby(lambda t:t.year); T_=g.agg(funding=('f','mean'),tbill=('b','mean'),short=('s','mean'),net_points=('r','mean')); T_['when_short']=g.fs.sum()/g.s.sum(); T_['neg_days_share']=g.f.apply(lambda x:(x<0).mean()*100); print(T_.round(2)); m30=Y.f[Y.index>='2019-09-10'].rolling(30).mean(); print('lowest 30-day mean',m30.min(),m30.idxmin(),'lowest 365',Y.f[Y.index>='2019-09-10'].rolling(365).mean().min()); m=Y.f.rolling(30).mean()[Y.index>='2019-10-10']; print('days with 30-day mean under T-bills %',(m<Y.b[m.index]).mean()*100)
