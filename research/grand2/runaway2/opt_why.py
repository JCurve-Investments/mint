"""Root cause and controls of test A. usage: opt_why.py design|all"""
from opt import *
A,Z=('2024-11-21','2025-02-28');X=data(A,Z);HS={c:np.array(h) for c,h in json.load(open(OUT+'halfspread.json')).items()};Z0={c:h*0 for c,h in HS.items()}
import opt
def gross(d,exit,sell=False,sub=None):
    """before all costs, exit at the mark itself"""
    t0=opt.tick;opt.tick=lambda p:0*p+0.;
    R=[]
    for c,(x,st) in X.items():
        opt.tick=t0;r=fills(x,d,sell);opt.tick=lambda p:np.zeros_like(p,dtype=float);r=r if sub is None else r[sub(r)];R.append(outcomes(x,r,Z0[c],st,exit,sell,0))
    opt.tick=t0;return pd.concat(R,ignore_index=True)
for sell in(False,True):
    for d in(.2,.3,.5):
        for n,f in(('all',None),('mark under .001',lambda r:r.mark<.001),('mark .001+',lambda r:r.mark>=.001),('liquidations',lambda r:r.liquidation.notna())):
            for e in('X5','XE'):
                r=gross(d,e,sell,f)
                if len(r)>5: stat(r,A,Z,f"{'offer' if sell else 'bid'} {d} {e} {n} gross")
print('does the mark come to the print? mark after 5 min or more against mark before, coin move taken out')
for c,(x,_) in X.items():
    B=x._by
    for sell in(False,True):
        for lo,hi in((.1,.2),(.2,.3),(.3,.5),(.5,1.),(1.,9.)):
            g=(x.price/x.mark-1)*(1 if sell else -1);q=x[x.plain&(x.mark>=.001)&(g>lo)&(g<=hi)&(x.direction==('buy' if sell else 'sell'))&(x['T']>1/365)]
            a=[];st=[]
            for y in q.itertuples():
                tt,mm,ss=B[y.instrument_name];i=np.searchsorted(tt,y.timestamp+300000)
                while i<len(tt) and not np.isfinite(mm[i]): i+=1
                if i<len(tt) and tt[i]<y.timestamp+86400000: a.append((mm[i]*ss[i]-y.mark*y.index_price-y.delta*(ss[i]-y.index_price))/((y.price-y.mark)*y.index_price))
                st.append(abs(y.fair/y.mark-1))
            if len(a)>20: print(c,'buy above' if sell else 'sell below',lo,hi,'n',len(a),'mark moved toward the print, median share',round(np.median(a),2),'mean trimmed',round(stats.trim_mean(a,.1),2),'mark 1 min stale by',round(np.median(st),3))
print('controls')
rng=np.random.default_rng(5)
# random: bought at fair of a minute ago at random ordinary taker sells, usual costs
R=[];P=[]
for c,(x,st) in X.items():
    q=x[x.plain&(x.direction=='sell')&np.isfinite(x.fair)&(x.mark>=.001)&(x['T']>1/365)].sample(3000,random_state=1).sort_values('timestamp');q=q.assign(P=q.mark,amt=q.amount/2,print=q.price)
    R.append(outcomes(x,q,HS[c],st,'X5'));P.append(outcomes(x,q.assign(P=np.floor(q.mark*.6/tick(q.mark*.6))*tick(q.mark*.6)),HS[c],st,'X5',mu=2))
stat(pd.concat(R),A,Z,'random sells, bought at mark');stat(pd.concat(P),A,Z,'planted: the same 40% low, cost x2')
