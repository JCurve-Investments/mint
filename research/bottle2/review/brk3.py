from brk import *
E=ev(-1); E=E.dropna(subset=['p_taker']); E['srel']=E.rel/E.sd; N=E[E.t>='2021-12-12']; ct=('past','sd','size','r5','r20')
print('lows, taker share, over the median coin:',link(N,'p_taker','srel'),'controls',link(N,'p_taker','srel',ctl=ct),'same day',link(N,'p_taker','f',ctl=ct,by='t',mn=8))
for k in(0,1): print(' half',k,link(N[N.half==k],'p_taker','srel'),end='')
print({y:link(N[N.t.dt.year==y],'p_taker','srel') for y in range(2022,2026)}); print(' 2020-21',link(E[E.t<'2021-12-12'],'p_taker','srel'),link(E[E.t<'2021-12-12'],'score','srel'))
H=ev(1).dropna(subset=['p_taker']); H['srel']=H.rel/H.sd; print('highs taker, controls',link(H[H.t>='2021-12-12'],'p_taker','srel',ctl=ct),'2020-21',link(H[H.t<'2021-12-12'],'p_taker','srel'))
# planted true coin information of .10 inside the day: does the same-day measure see it?
x=N.copy(); hit=[]
for i in range(20): x['pl']=x.srel.rank(pct=True).sub(.5)*.1/.29+rng.standard_normal(len(x)); s=link(x,'pl','srel',B=200).split(); hit.append(float(s[0])/float(s[1].strip('(,'))>2)
print('planted .10 seen',np.mean(hit))
# simulation: market is a pure random walk, coins = market only, clue = minus past 5-day market move
o=[]
for i in range(200):
    w=np.r_[0,np.cumsum(rng.standard_normal(1300))]; t=np.arange(30,1270); c=-(w[t]-w[t-5]); f=w[t+20]-w[t]; g=(t-30)//30; dfm=pd.DataFrame(dict(c=c,f=f,g=g)); a=dfm.groupby('g').c.rank(); b=dfm.groupby('g').f.rank(); o.append(np.corrcoef(a-a.groupby(g).transform('mean'),b-b.groupby(g).transform('mean'))[0,1])
print('pure random walk, no information, inside-month link of (minus past 5 days): %.3f (spread %.3f)'%(np.mean(o),np.std(o)))
