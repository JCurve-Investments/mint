"""S1a/b/c as in PLAN.md. usage: s1.py dev|exam"""
import sys,warnings; warnings.filterwarnings('ignore'); from com import *
D=pd.read_pickle('/tmp/bk/structure/s1.pkl'); C,U,P=D['cm'],D['um'],D['P']; idx=C.index; R={k:(P[k].shift(-1)/P[k]-1).reindex(idx) for k in P}; ok=C.notna()&U.notna()&R['cm'].notna()&R['um'].notna(); C,U=C.where(ok),U.where(ok); Gp=C-U; tb=TB.reindex(idx).ffill()
# a price jump of one contract alone that is gone next day would be a bad print: list, never cut
def hyst(g,hi,lo):
    o=np.zeros(len(g)); s=0.
    for i,x in enumerate(g):
        if x!=x: s=0.
        elif s==0: s=np.sign(x) if abs(x)>=hi else 0.
        elif np.sign(x)!=s or abs(x)<lo: s=np.sign(x) if (np.sign(x)!=s and abs(x)>=hi) else 0.
        o[i]=s
    return o
def upkeep(r,s,fee):
    """bring legs level after each 20% move"""
    o=np.zeros(len(r)); m=1.
    for i in range(len(r)):
        if s[i]==0: m=1.; continue
        m*=1+(r[i] if r[i]==r[i] else 0)
        if abs(m-1)>.2: o[i]=.2*2*fee; m=1.
    return o
def pair(coins,n=30,hi=.06,lo=.01,fee=.0005,delay=0,lev=1.,G=None,gross=False,sig=None):
    O={};S={}
    for c in coins:
        s0=(Gp if sig is None else sig)[c] if sig is None or c in sig else None; g=s0.rolling(n,min_periods=int(.8*n)).mean().shift(1+delay)*365; w=ok[c].values; g=g.where(ok[c]); s=hyst(g.values,hi,lo)
        # +1: coin contract dearer -> short it, long the dollar contract
        x=s*(Gp[c].values-(R['cm'][c].values-R['um'][c].values)); x=np.where(s!=0,x,0.); fund=np.where(s!=0,s*Gp[c].values,0.)
        ch=np.abs(np.diff(s,prepend=0.)); ch[~w]=0; cost=ch*2*fee+upkeep(R['um'][c].values,s,fee)
        # leaving when a contract ends: charged on the last live day
        last=np.flatnonzero(w)
        if len(last) and s[last[-1]]!=0: cost[last[-1]]+=2*fee
        O[c]=pd.Series(np.where(w,(x-(0 if gross else cost))*lev-(s!=0)*tb.values,np.nan),idx); S[c]=pd.DataFrame(dict(s=s,fund=fund,basis=x-fund,cost=cost,w=w),idx)
    return pd.DataFrame(O),S
def cell(O,mode):
    A=[c for c in O if half(c)=='A']; Bh=[c for c in O if half(c)=='B']; cut='2023-12-31'
    if mode=='dev': return {'dev A <2024':O[A][:cut]}
    E=O.copy(); E.loc[:cut,A]=np.nan
    return {'EXAM all':E,'A 2024+':O[A]['2024':],'B <2024':O[Bh][:cut],'B 2024+':O[Bh]['2024':],'B before Jul 2022 (fresh)':O[Bh][:'2022-06-30']}
book=lambda O:O.mean(axis=1).dropna()
if __name__=='__main__':
    mode=sys.argv[1]; allc=list(C.columns)
    forms={'S1a 30d 6/1 taker':{}, 'no costs, T-bills charged':dict(gross=True),'resting .02%':dict(fee=.0002),'double cost':dict(fee=.001),'three times':dict(lev=3.),'one more day':dict(delay=1),'7d 10/2':dict(n=7,hi=.10,lo=.02),'30d 3/0':dict(hi=.03,lo=0.),'30d 10/2':dict(hi=.10,lo=.02),'14d 6/1':dict(n=14)}
    for k,a in forms.items():
        O,S=pair(allc,**a)
        for n,o in cell(O,mode).items():
            b=book(o)
            print(f'{k:28s} {n:26s}',f(blk(b)),'sharpe',f(sharpe(b),2),'worst month',desc(b)['worst_month'])
        if k=='S1a 30d 6/1 taker':
            for n,o in cell(O,mode).items():
                b=book(o); print('   by year',b.groupby(b.index.year).sum().mul(100).round(1).to_dict()); print('   weak',cond(b)); T=pd.concat([S[c].loc[o[c].dropna().index] for c in o if o[c].notna().any()]); z=T.s!=0; print('   in use',round(z.mean(),2),'a year while in: funding %.1f, price gap %.1f, cost %.1f'%tuple(36500*T[q][z].mean() for q in('fund','basis','cost')),'share long coin contract',round((T.s[z]<0).mean(),2))
    # placebo: signal of another coin
    rng=np.random.default_rng(0); pl=[]
    for _ in range(30):
        q=rng.permutation(allc); g=Gp.copy(); g.columns=q; O,_s=pair(allc,sig=g[allc]); pl.append(blk(book(list(cell(O,mode).values())[0]))[0])
    print('placebo other coin: mean',round(np.mean(pl),2),'95%',round(np.percentile(pl,95),2))
    # plant: 5 points a year... extra gap in random 60-day spells (sign by spell), size 15% a year in a third of the time
    keep=Gp.copy(); G2=Gp.copy()
    for c in allc:
        for a in range(0,len(idx),60):
            if rng.random()<1/3: G2.iloc[a:a+60,G2.columns.get_loc(c)]+=rng.choice([-1,1])*.15/365
    Gp=G2; O,_s=pair(allc); print('planted 15%/yr gap in a third of 60-day spells:',f(blk(book(list(cell(O,mode).values())[0])))); Gp=keep
    # payer check
    g=(Gp.rolling(30,min_periods=24).mean().shift(1)*365).iloc[::30]; nx=(Gp.iloc[::-1].rolling(30,min_periods=24).mean().iloc[::-1]*365).iloc[::30]; a=cell(g,mode); q=cell(nx,mode); n=list(a)[0]; z=pd.concat([a[n].stack().dropna(),q[n].stack().dropna()],axis=1).dropna(); ic=[t[0].rank().corr(t[1].rank()) for _,t in z.groupby(level=0) if len(t)>=4]; print('rank link of gap with next 30 days:',round(np.mean(ic),2),f'({np.std(ic)/len(ic)**.5:.2f})',len(ic),'months; slope',round(np.polyfit(z[0],z[1],1)[0],2))
    for n,o in cell(Gp*365,mode).items(): print('mean gap coin minus dollar',n,(100*o.stack().dropna().groupby(lambda i:i[0].year).mean()).round(1).to_dict())
    bc=(Gp.rolling(30).mean()*36500)
    if mode=='exam': print('BTC gap by year',(Gp.BTC*36500).groupby(idx.year).mean().round(1).to_dict(),'weak',cond(Gp.BTC)); o=pair(['BTC'])[0].BTC; print('BTC pair alone',f(blk(o)),o.groupby(o.index.year).sum().mul(100).round(1).to_dict(),cond(o)); o=pair(['ETH'])[0].ETH; print('ETH pair alone (its years before 2024 are development)',f(blk(o)),o.groupby(o.index.year).sum().mul(100).round(1).to_dict())
