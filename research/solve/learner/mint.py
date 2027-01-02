"""MINT's own markets, all years seen: Bitcoin (form B, daily close, target .40) and gold GLD (form G, target .12). Learners are taught by the development coins / funds and the market itself"""
from learner2 import *; from floor import capped; from d2a import clones,C,I0; from d2c import learn2
from score import *; import pan,warnings; warnings.filterwarnings('ignore')
D=dev(); r_=pickle.load(open(W+'d2a.pkl','rb')); b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']).set_index('open_time')[:'2025-06-30']; b=b.resample('D').agg(dict(close='last',high='max',low='min')).ffill(); g=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','h','l','c','adj']); g=g[g.m=='GLD']; g=g.set_index(pd.to_datetime(g.date)).sort_index()[:'2025-06-30']
def mk(c,h,l,adj,ppy,cost,kind):
    d=pd.DataFrame(dict(c=adj,cc=c,h=h,l=l)).dropna(); ix,p,rg,still=clean(d,kind); dt=np.r_[np.diff(ix.values)/np.timedelta64(1,'D'),1.]; ex=np.r_[p[1:]/p[:-1]-1,0.]-pan.TB.reindex(ix,method='ffill').fillna(.02).values/365*dt; return dict(kind=kind,ppy=ppy,ix=ix,p=p,ex=ex,cost=cost,rg=rg,still=still*False)

for nm,M,pool_,f,tg,start,lag in(('Bitcoin',mk(b.close,b.high,b.low,b.close,365.,.001,'coin'),('coin',),'B',.40,'2015-10-01',0),('Gold',mk(g.c,g.h,g.l,g.adj,252.,.0005,'fund'),('fund',),'G',.12,'2006-01-01',1)):
    M=prep(M); M['s0']=max(M['s0'],int(M['ix'].searchsorted(pd.Timestamp(start)))); Ds=[prep(m) for m in D.values() if m['kind'] in pool_]; cal,X,Y,DN=stack2([M]+Ds,5,lag); Ws,FF=learn(X.astype(float),Y.astype(float),DN,TW2,.5**(1/(5*M['ppy'])),60.,10.,5,np.ones(len(N2))); v=swing(M,cal,FF,0); vy=lambda x:np.fmax(x*M['ppy']**.5,1e-4); T=np.full(len(v),tg); sz=lambda x,t=T:np.minimum(t/vy(x),1.); med=pd.Series(vy(M['v'])).expanding(60).median().values
    M['u']=M['ex']/tg; M['cs']=np.full(len(v),M['cost']/tg); H0=hold(M,f,sz(M['v'])); n0=int(3*M['ppy']); md=.7*med; down=tg*np.fmin(pd.Series(vy(M['v'])).expanding(60).median().values/med[n0],1.); fu=pd.Series(np.r_[M['r'][1:]**2,np.nan])[::-1].rolling(20,min_periods=1).mean()[::-1].fillna(1e9).values**.5; HL=hold(M,f,sz(v)); HC,low=capped(H0,HL,M['ex'],M['cost'])
    out={'1 swing learner':HL,'1 with the floor':HC,'perfect sight 20 days':hold(M,f,sz(fu)),'3 normal swing, only down':hold(M,f,sz(M['v'],down)),'no size by swing':hold(M,f,np.full(len(v),.7))}
    Z=np.array([A[f] for m,k,p,A in r_ if k in pool_]+[clones(M,f)]).astype(float); ok=(Z[:,0,5].sum(1)/M['ppy']>=1)&(Z[:,I0,1].sum(1)>0); ch=learn2(Z[ok],np.full(ok.sum(),M['ppy']),'free'); hp=np.zeros(len(v)); 
    for k in sorted(set(ch)): q=M['per']==k
    for k in sorted(set(ch)):
        h,p,bd=C[k]; z=vy(ew(M['r'],.5**(1/h)))/(tg/.7); H=hold(M,f,np.minimum(.7*z**-p,1.),bd); q=np.isin(M['per'],[t for t in range(NH) if ch[t]==k]); hp[q]=H[q]
    out['2 clones, grade without profit']=hp
    print('\n',nm,M['ix'][M['s0']].date(),'to',M['ix'][-1].date(),'forecast gain',round(ql(M,v),3),'; last clone',C[ch[-2]])
    y=years(M); r0=pl(M,H0)[M['s0']:-1]*tg; print('  twin: reward %.2f'%(r0.mean()/r0.std()*M['ppy']**.5),'yearly swing %.1f%%'%(100*r0.std()*M['ppy']**.5)); sw=r0.std()*M['ppy']**.5*100/10; S={}
    for k,H in out.items():
        c=compare(M,H,H0); o=[]
        for key in 'nd': d=c[key]; k_=y>0; gg=d.sum()/y.sum(); e=d-gg*y; o.append((gg*sw,(e**2).sum()**.5/y.sum()*sw))
        x=pl(M,H)[M['s0']:-1]*tg; cum=lambda z:(lambda q:100*(1-q/np.maximum.accumulate(q)).max())(np.cumprod(1+z)); print(f"  {k:32s} gain a year on the half, points: {o[0][0]:+.2f} ({o[0][1]:.2f}); double cost {o[1][0]:+.2f}; yearly fall ratio {c['fall'][0]/c['fall'][1]:.3f}; worst fall at equal swing {cum(x*r0.std()/x.std()):.1f} against {cum(r0):.1f}"); S[k]=H
    print('  floor: lowest learner/twin wealth',round(low,3),'; without floor',round(float(np.min(np.cumprod((1+HL*M['ex']-M['cost']*np.abs(np.diff(HL,prepend=0)))/(1+H0*M['ex']-M['cost']*np.abs(np.diff(H0,prepend=0)))))),3))
    pd.DataFrame(dict(twin_hold=H0,learner_hold=HL,floor_hold=HC,twin_swing=M['v'],learner_swing=v,excess_next_day=M['ex']),index=M['ix'])[M['s0']:].round(6).to_csv(f'daily_{nm.lower()}.csv')
