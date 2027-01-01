"""R: is there a lasting health to learn? how much to listen to own past, learnt on other markets. python3 r.py dev|exam"""
import sys; PH=sys.argv[1]; sys.argv=['h2.py','none']; from h2 import *; import pickle
YA=pickle.load(open('/tmp/six_learner.pkl','rb')); YH,KD=YA[3],YA[4]
def years(D,ppy,mn=.8):
    O={}
    for m,x in D.items(): g=x.groupby(x.index.year); z=g.mean()/g.std()*ppy**.5; O[m]=z[(g.size()>=mn*ppy)&(g.std()>0)&((x!=0).groupby(x.index.year).mean()>.2)]
    return pd.DataFrame(O)
def own(Z,a,b,lab,per=1):
    """Z: years x markets. predict each ratio from own past; take the year's mean of all markets off the target (common part told apart)"""
    Z=Z.copy(); Mn=Z.expanding().mean().shift(1).where(Z.notna().cumsum().shift(1)>=3)
    out={}
    for nm,X in(('last year',Z.shift(1)),('years 2 to 5 ago',Z.shift(2).rolling(4,min_periods=3).mean()),('all own past',Mn)):
        for dem in(0,1):
            Yt=Z; Xt=X
            if dem: Yt=Z.sub(Z.mean(axis=1),axis=0); Xt=X.sub(X.mean(axis=1),axis=0)
            y=Yt.loc[a:b].stack(); x=Xt.loc[a:b].stack(); i=y.index.intersection(x.index); y,x=y[i],x[i]; x=x-x.mean(); y=y-y.mean(); k=(x*y).sum()/(x*x).sum(); u=(x*(y-k*x)).groupby(level=0).sum(); G=len(u); se=(u**2).sum()**.5/(x*x).sum()*(G/(G-1))**.5; out[(nm,dem)]=(k,se)
            print(f'{lab:26s} {nm:17s} {"against the other markets" if dem else "as it is":26s} K {k:+.3f} ({se:.3f}) n {len(y)} years {G}')
    # lasting part: mean product of different years of one market, both less the year mean
    W=Z.loc[a:b]; W=W.sub(W.mean(axis=1),axis=0); c=[]; yy=W.index
    for L in range(1,6): q=(W*W.shift(L)).mean(axis=1).dropna(); c.append((L,q.mean(),q.std()/len(q)**.5))
    P=(W*W.shift(1)).stack().groupby(level=0).mean(); print(f'{lab:26s} product of two years of one market, 1 to 5 years apart:',' '.join(f'{v:+.3f} ({s:.3f})' for _,v,s in c),f'| spread in one year {W.stack().std():.2f}'); return out
def minuteyears():
    Z=pd.read_pickle('/tmp/c2learn/h1.pkl'); D=pd.DataFrame({s:Z[s]['1D'] for s in ALL+['btc']}); return D
if PH=='dev':
    print('trend engine, yearly ratio (excess over T-bills)'); E={m:(x.F-x.C).replace([np.inf,-np.inf],np.nan).dropna() for m,x in YH.items()}; Zy=years(E,252); Zy.to_pickle('/tmp/c2learn/zy.pkl')
    sh=[m for m in Zy if KD[m]=='share']; ns=[m for m in Zy if KD[m]!='share']; own(Zy[sh],1980,2009,'Yahoo shares to 2009'); own(Zy[ns],1980,2009,'Yahoo others to 2009')
    Q=minuteyears(); H=Q[ALL].groupby(Q.index.year).sum(min_count=3)/4**.5*2; H=H.loc[2009:2016]; own(H,2009,2016,'28 minute markets to 2016')
else:
    Zy=pd.read_pickle('/tmp/c2learn/zy.pkl'); sh=[m for m in Zy if KD[m]=='share']; ns=[m for m in Zy if KD[m]!='share']; own(Zy[sh],2010,2024,'Yahoo shares 2010 on'); own(Zy[ns],2010,2024,'Yahoo others 2010 on')
    Q=minuteyears(); H=Q[ALL].groupby(Q.index.year).sum(min_count=3)/4**.5*2; own(H,2017,2024,'28 minute markets 2017 on')
