"""H1, H2, H3, M1, M3: the 200-day rule, the smooth rule and 'never two brakes at once' on markets other than Bitcoin and gold."""
from base4 import *; from scipy import stats; O={}
@njit(cache=True)
def bookm(p,sg,vol,mu,low,ppy,tgt,mode,brk,band=.2):
    """mode 0 no rule, 1 hard (change of state trades at once), 2 smooth multiplier mu, 3 hard but never both brakes. returns holdings"""
    n=len(p); w=np.zeros(n); eq=pk=1.; h=0.; was=False
    for i in range(n):
        if i: eq*=1+h*(p[i]/p[i-1]-1); pk=max(pk,eq)
        b=.5 if (brk and eq<.85*pk) else 1.; m=1.
        if mode==1 or mode==3: m=.5 if low[i] else 1.
        if mode==2: m=mu[i]
        f=min(m,b) if mode==3 else m*b; t=0.
        if sg[i]>0 and vol[i]==vol[i] and vol[i]>0: t=min(min(tgt/(vol[i]*ppy**.5),1.)*f,.85)
        if abs(t-h)>band or (t==0 and h>0) or ((mode==1 or mode==3) and low[i]!=was and t!=h): h=t
        was=low[i]; w[i]=h
    return w
def prep(p,look,ma=200): 
    s=pd.Series(p); v=ewsd(np.r_[np.nan,p[1:]/p[:-1]-1]); m=s.rolling(ma).mean().values; return (s>s.shift(look)).values.astype(float),v,np.where(np.isfinite(m),p/m-1,0.)
def smooth(x,wd): return np.clip(.5+.5*(x+wd)/(2*wd),.5,1.)
def rets(p,w,fee,lag): w=np.r_[np.zeros(lag+1),w][:len(p)]; r=np.r_[0.,p[1:]/p[:-1]-1]; return w*r-np.abs(np.diff(w,append=w[-1]))*fee,w
def study(P,look,ppy,tgt,fee,lag,a,z,L,copies=200,wd=.10,seed=3,band=.2,floor=0.):
    """P: name -> price Series. returns pooled daily series and per-market facts"""
    F={k:{} for k in('none','twin','rule','smooth','one','smooth5','smooth20')}; H=[]; pre={}
    for k,s in P.items():
        p=s.values.astype(float); sg,v,x=prep(p,look); low=x<0; pre[k]=(p,sg,v,low,s.index); q={}
        for n,m,mu in(('none',0,x),('rule',1,x),('smooth',2,smooth(x,wd)),('one',3,x),('smooth5',2,smooth(x,.05)),('smooth20',2,smooth(x,.2))):
            y,w=rets(p,bookm(p,sg,v,mu,low,ppy,tgt,m,True,band),fee,lag); q[n]=(pd.Series(y,s.index)[a:z],w[(s.index>=a)&(s.index<=z)])
        c=q['rule'][1].mean()/max(q['none'][1].mean(),1e-9)
        if len(q['none'][0])<250 or q['none'][1].mean()<=floor: continue
        for n in q: F[n][k]=q[n][0]
        F['twin'][k]=c*q['none'][0]; f=lambda y:100*float(mdd(np.asarray(y))); H.append((k,c,36500*0+100*ppy*float((q['rule'][0]-c*q['none'][0]).mean()),f(F['twin'][k])-f(q['rule'][0]),f(q['rule'][0])-0, 100*ppy*(q['smooth'][0]-q['smooth'][0].std()/q['rule'][0].std()*q['rule'][0]).mean() if q['rule'][0].std()>0 else 0.))
    X={n:pd.DataFrame(F[n]).mean(axis=1) for n in F}; H=pd.DataFrame(H,columns='market c timing fall_saved fall smooth_gain'.split()); o=dict(markets=len(H),from_=str(X['none'].index[0].date()),to=str(X['none'].index[-1].date()),average_holding_share=float(H.c.mean()))
    def T(d): d=np.asarray(d); m=len(d)//L; g=100*ppy*float(d.mean()); e=100*ppy*float(d[cb(len(d),1000,L)].mean(1).std()); return dict(points=g,error=e,t=g/e,blocks=m,p=float(stats.t.sf(g/e,m-1)))
    es=lambda x,y:x-x.std()/y.std()*y
    o['timing (rule - twin)']=T(X['rule']-X['twin']); o['timing at equal swing']=T(es(X['rule'],X['twin'])); o['rule against no rule at equal swing']=T(es(X['rule'],X['none']))
    for n in('smooth','one','smooth5','smooth20'): o[f'{n} - hard, equal swing']=T(es(X[n],X['rule']))
    o['share of markets: timing above 0']=float((H.timing>0).mean()); o['share of markets: smaller worst fall than twin']=float((H.fall_saved>0).mean()); o['mean worst fall saved']=float(H.fall_saved.mean()); o['share of markets: smooth better']=float((H.smooth_gain>0).mean())
    o['pooled worst fall: none, twin, rule, smooth']=[100*float(mdd(X[n].values)) for n in('none','twin','rule','smooth')]; o['pooled swing']={n:100*float(X[n].std()*ppy**.5) for n in('none','twin','rule','smooth','one')}; o['pooled return a year']={n:100*ppy*float(X[n].mean()) for n in('none','twin','rule','smooth','one')}
    if copies:
        g=np.random.default_rng(seed); V=[]
        for b in range(copies):
            u=g.uniform(.15,.85); D={}; fs=[]
            for k in H.market:
                p,sg,v,low,ix=pre[k]; lo=np.roll(low,int(u*len(low))); y,w=rets(p,bookm(p,sg,v,v,lo,ppy,tgt,1,True,band),fee,lag); se=(ix>=a)&(ix<=z); n0=F['none'][k]; w0=w[se].mean(); c=w0/rets(p,bookm(p,sg,v,v,low,ppy,tgt,0,True,band),fee,lag)[1][se].mean(); d=y[se]-c*n0.values; D[k]=pd.Series(d,n0.index); fs.append(100*float(mdd(c*n0.values)-mdd(y[se])))
            V.append((100*ppy*float(pd.DataFrame(D).mean(axis=1).mean()),np.mean(fs)))
        V=np.array(V); o['shifted copies: timing mean, 5%, 95%']=[V[:,0].mean(),*np.quantile(V[:,0],[.05,.95])]; o['chance a shifted copy times as well']=float((V[:,0]>=o['timing (rule - twin)']['points']).mean()); o['chance a shifted copy saves as much fall']=float((V[:,1]>=o['mean worst fall saved']).mean()); o['shifted copies: mean fall saved']=float(V[:,1].mean())
    return o,X,H
if __name__=='__main__':
    # method checks on made-up markets
    g=np.random.default_rng(8); D0=pd.date_range('2018-01-01','2025-06-30'); n=len(D0)
    @njit(cache=True)
    def plant(z,k):
        p=np.empty(len(z)); p[0]=100.
        for i in range(1,len(z)): lo=i>200 and p[i-1]<p[i-200:i].mean(); p[i]=p[i-1]*np.exp(z[i]+(k if lo else 0.)/365)
        return p
    def fake(kind,m=150):
        Q={}; com=g.normal(0,.03,n)
        for i in range(m):
            r=.7*com+g.normal(0,.04,n)
            if kind=='regimes':
                st=np.zeros(n,bool); j=0; s=False
                while j<n: q=int(g.exponential(300)); st[j:j+q]=s; s=not s; j+=q
                r=r+np.where(st,-.6,.6)/365
            Q[f'f{i}']=pd.Series(plant(r-.5*.045**2,-.6 if kind=='state' else 0.),D0)
        return Q
    for k in('walk','regimes','state'): o,_,_=study(fake(k),30,365,.4,.0015,0,'2018-01-01','2025-06-30',91,copies=0); O['made-up: '+k]={q:o[q] for q in('timing (rule - twin)','smooth - hard, equal swing','one - hard, equal swing')}; print(k,clean(O['made-up: '+k]))
    p=np.exp(np.cumsum(g.normal(0,.04,1500))); q=p.copy(); q[1000:]*=2; f=lambda p:(lambda s,v,x:np.c_[bookm(p,s,v,smooth(x,.1),x<0,365,.4,1,True),bookm(p,s,v,smooth(x,.1),x<0,365,.4,2,True)])(*prep(p,30)); O['later prices move earlier holdings by']=float(np.abs(f(p)[:1000]-f(q)[:1000]).max()); print(O['later prices move earlier holdings by'])
    # H1 coins
    d=pd.read_parquet(RAW+'/income/coins.parquet',columns=['s','date','c']); d['date']=pd.to_datetime(d.date); d=d[(d.date<END)&(d.c>0)]; assert d.date.max()<END
    STABLE=set('USDC BUSD TUSD PAX USDP USDS USDSB FDUSD DAI SUSD AEUR EURI XUSD USD1 BFUSD EUR GBP AUD BRL TRY RUB UAH NGN ZAR IDRT BIDR BKRW BVND VAI PAXG XAUT WBTC BTC WBETH BETH BNSOL'.split()); import re
    C={}
    for s,x in d.groupby('s'):
        b=s[:-4]
        if b in STABLE or (re.search(r'(UP|DOWN|BULL|BEAR)$',b) and b not in('JUP','SYRUP','SUPER')): continue
        x=x.set_index('date').c.sort_index(); x=x[~x.index.duplicated()]; gp=(x.index.to_series().diff().dt.days>=3).cumsum().values; r=x.pct_change().values; br=np.nan_to_num(r)>5; gp=gp+np.cumsum(br)
        for j in np.unique(gp):
            y=x[gp==j]; y=y.reindex(pd.date_range(y.index[0],y.index[-1])).ffill()
            if len(y)>=400: C[f'{b}_{j}']=y
    print(len(C),'coins'); o,XC,HC=study(C,30,365,.4,.0015,0,'2018-01-01','2025-06-30',91); O['H1 coins']=o
    o2,_,_=study(C,30,365,.4,.0030,0,'2018-01-01','2025-06-30',91,copies=0); O['H1 coins, double cost']={k:o2[k] for k in('timing (rule - twin)','smooth - hard, equal swing','one - hard, equal swing')}
    KN='ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT'.split(); o3,_,_=study({k:v for k,v in C.items() if k.split('_')[0] not in KN},30,365,.4,.0015,0,'2018-01-01','2025-06-30',91,copies=0); O['H1 without the ten coins of the older bench']={k:o3[k] for k in('markets','timing (rule - twin)')}
    # H2 old time
    e=pd.read_parquet(RAW+'/early/cm.parquet'); e=e[e.asset!='btc'].dropna(subset=['PriceUSD']); e['time']=pd.to_datetime(e.time).dt.tz_localize(None); e=e[e.time<END]; Q={}
    for s,x in e.groupby('asset'): y=x.set_index('time').PriceUSD.sort_index(); y=y[~y.index.duplicated()]; y=y.reindex(pd.date_range(y.index[0],y.index[-1])).ffill(); Q[s]=y
    o,XE,_=study(Q,30,365,.4,.0015,0,'2014-01-01','2019-12-31',91); O['H2 nine old coins to 2019']=o; o2,_,_=study(Q,30,365,.4,.0030,0,'2014-01-01','2019-12-31',91,copies=0); O['H2 double cost']={k:o2[k] for k in('timing (rule - twin)',)}
    # H3 other markets
    Pn={k:s[s.index<END] for k,(s,ppy,kind) in panel().items() if kind!='coin' and 'GDX' not in k and 'GLD' not in k and 'IAU' not in k and 'GC' not in k}; print(len(Pn),'other markets')
    o,XO,HO=study(Pn,21,252,.12,.0005,1,'2005-01-01','2025-06-30',63); O['H3 other markets']=o; o2,_,_=study(Pn,21,252,.12,.0010,1,'2005-01-01','2025-06-30',63,copies=0); O['H3 double cost']={k:o2[k] for k in('timing (rule - twin)','smooth - hard, equal swing','one - hard, equal swing')}
    for nm,PP,ar in(('H1 coins',C,(30,365,.4,.0015,0,'2018-01-01','2025-06-30',91)),('H2 nine old coins to 2019',Q,(30,365,.4,.0015,0,'2014-01-01','2019-12-31',91)),('H3 other markets',Pn,(21,252,.12,.0005,1,'2005-01-01','2025-06-30',63))): x,_,_=study(PP,*ar,copies=0,band=.05,floor=.05); O[nm+', band .05 (A1, not registered)']={k:v for k,v in x.items() if 'smooth5' not in k and 'smooth20' not in k}
    x,_,_=study(C,30,365,.4,.0015,0,'2019-01-01','2025-06-30',91,copies=0); O['H1 coins from 2019']={k:x[k] for k in('timing (rule - twin)','smooth - hard, equal swing','one - hard, equal swing','share of markets: smaller worst fall than twin','pooled worst fall: none, twin, rule, smooth','pooled swing')}
    fam={'H1 timing, coins':O['H1 coins']['timing (rule - twin)']['p'],'H2 timing, old coins':O['H2 nine old coins to 2019']['timing (rule - twin)']['p'],'H3 timing, other markets':O['H3 other markets']['timing (rule - twin)']['p'],'M1 smooth, coins':O['H1 coins']['smooth - hard, equal swing']['p'],'M1 smooth, others':O['H3 other markets']['smooth - hard, equal swing']['p'],'M3 one brake, coins':O['H1 coins']['one - hard, equal swing']['p'],'M3 one brake, others':O['H3 other markets']['one - hard, equal swing']['p']}
    ks=sorted(fam,key=fam.get); m=0; O['Holm over 7']={}
    for i,k in enumerate(ks): m=max(m,min(1,(7-i)*fam[k])); O['Holm over 7'][k]=[fam[k],m]
    yr=lambda X,ppy:{int(y):100*float((X['rule']-X['twin'])[str(y)].sum()) for y in sorted(set(X['rule'].index.year))}; O['H1 by year']=yr(XC,365); O['H2 by year']=yr(XE,365); O['H3 by year']=yr(XO,252)
    for k,v in O.items():
        if k.startswith('made'): continue
        print(k); [print('   ',a,clean(b)) for a,b in v.items()] if isinstance(v,dict) else print(v)
    save4('a4_markets',O)
