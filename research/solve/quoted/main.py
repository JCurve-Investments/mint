"""The sealed tests 1 to 3 and the fixed comparisons."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/quoted'); from lib import *
MAIN={c:['bn'] for c in 'ADA BNB DOT LINK SOL'.split()}|{c:['bn','kr'] for c in 'LTC XRP BCH'.split()}
ETH={'ETH':['bn','kr','drb']}
def load(M=MAIN|ETH,**kw): return {(v,c):front(panel(v,c,**kw)[0]) for c in M for v in M[c]}
def pool(D,M,f):
    """f(p,venue) -> daily series (NaN when not alive); mean over venues in a coin, then over coins alive"""
    Z=pd.DataFrame({c:pd.DataFrame({v:f(D[v,c],v) for v in M[c] if (v,c) in D}).mean(axis=1) for c in M}); return Z.mean(axis=1),Z
def alive(p): 
    k=p.yb.notna().shift(1).fillna(False).astype(bool); first=k.idxmax(); return k&(p.index>=first)
def part(kind,k=1.,enter=.10,lag=1,want=None):
    def f(p,v):
        live=p.yb.notna(); st=(live.astype(float) if kind=='always' else plain(p) if kind=='plain' else state(p.yb,p.rf,enter)) if want is None else want(p)
        return run(p,st.shift(lag).fillna(0),v,k).x.where(alive(p))
    return f
def share(enter=.10,kind='rule'):
    def f(p,v): st=p.yb.notna().astype(float) if kind=='always' else plain(p) if kind=='plain' else state(p.yb,p.rf,enter); return run(p,st.shift(1).fillna(0),v).held.where(alive(p))
    return f
def plain(p,c=.0044):
    s=0;o=[]
    for y,r,d in zip(p.yb,p.rf,p.dte):
        if np.isfinite(y):
            if s==0 and (y-r)*d/365>c: s=1
            elif s==1 and y<r: s=0
        else: s=0
        o.append(s)
    return pd.Series(o,p.index,dtype=float)
def E2(x): a,e=err(x); return a,max(e,err(x,182)[1])
def show(n,x): x=x.dropna(); a,e=E2(x); print(f'{n:52s} {a:+.2f} ({e:.2f})',yrs(x)); return a,e
if __name__=='__main__':
    D=load()
    print('BASIS a year in %, mean by year (quotes with 5 or more days left)'); 
    for k,p in D.items(): y=100*p.q*365/p.dte.where(p.dte>=5); print(k,y.groupby(p.index.year).median().round(1).to_dict(),'from',p.q.first_valid_index().date(),'no quote %.2f'%p.q[p.q.first_valid_index():].isna().mean())
    print('\nTEST 1'); al,_=pool(D,MAIN,part('always')); ru,Z=pool(D,MAIN,part('rule')); g=ru-al; show('always less bills',al); show('rule less bills',ru); a,e=show('GAIN (main)',g); print('   t %.2f'%(a/e),'first day',g.dropna().index[0].date())
    al2,_=pool(D,MAIN,part('always',2.)); ru2,_=pool(D,MAIN,part('rule',2.)); show('gain double cost',ru2-al2)
    y=g.groupby(g.index.year).sum(); best=y.idxmax(); show('gain without best year %d'%best,g[g.index.year!=best]); show('gain to 2021',g[:'2021']); show('gain since 2022',g['2022':]); show('rule less bills since 2022',ru['2022':])
    hs,_=pool(D,MAIN,share()); ha,_=pool(D,MAIN,share(kind='always')); m=hs.mean()/ha.mean(); print('average share in: rule %.2f always %.2f'%(hs.mean(),ha.mean())); show('(b) rule less always at the same average share',ru-m*al)
    pl,_=pool(D,MAIN,part('plain')); show('(a) plain arithmetic less bills',pl); show('(a) plain arithmetic less always',pl-al); show('(a) 10% rule less plain arithmetic',ru-pl)
    # pattern shifted in time, all coins together
    ix=al.dropna().index; W={k:state(p.yb,p.rf).reindex(ix).fillna(0).values for k,p in D.items()}; rng=np.random.default_rng(1); n=len(ix); out=[]
    for s in rng.integers(43,n-43,500):
        f=lambda key:(lambda p:pd.Series(np.roll(W[key],s),ix).reindex(p.index).fillna(0))
        z=pd.DataFrame({c:pd.DataFrame({v:part('x',want=f((v,c)))(D[v,c],v) for v in MAIN[c]}).mean(axis=1) for c in MAIN}).mean(axis=1); out.append([err(z-al)[0],err(z)[0]])
    out=np.array(out); print('shifted copies: gain mean %.2f, 95%% at %.2f; share as good as the rule %.3f'%(out[:,0].mean(),np.quantile(out[:,0],.95),(out[:,0]>=a).mean()))
    print('\nEACH COIN gain'); _,Za=pool(D,MAIN|ETH,part('always')); _,Zr=pool(D,MAIN|ETH,part('rule'))
    for c in Za: show('  '+c,Zr[c]-Za[c])
    K={c:['kr'] for c in('LTC','XRP','BCH')}; B={c:['bn'] for c in MAIN}; 
    for n,M in(('Kraken LTC XRP BCH (never opened)',K),('Binance eight coins',B),('ether: three exchanges',ETH),('ether Deribit alone',{'ETH':['drb']})): x1,_=pool(D,M,part('rule')); x0,_=pool(D,M,part('always')); show(n+': gain',x1-x0); show('      rule less bills',x1)
    x1,_=pool(D,MAIN,part('rule',lag=2)); x0,_=pool(D,MAIN,part('always',lag=2)); show('two sessions late',x1-x0)
    # spells
    flips=(hs>.5).astype(int)[hs.notna()]; print('independent events: flips of "most coins in" %d, spells out %d'%((flips.diff().abs()>0).sum(),((flips.diff()==-1).sum()+(flips.iloc[0]==0))),[str(i.date())+('+' if flips[i] else '-') for i in flips.index[flips.diff().abs()>0]])
    # (c) quoted or surprise, on days when the rule was out and the twin in
    def q(p,v): r=run(p,state(p.yb,p.rf).shift(1).fillna(0),v); a_=run(p,p.yb.notna().astype(float).shift(1).fillna(0),v); o=(a_.held.shift(1)>0)&(r.held.shift(1)==0); dd=pd.Series(np.r_[0,np.diff(p.index.values).astype('timedelta64[D]').astype(int)],p.index); return ((p.yb.shift(1)-p.rf.shift(1))*dd/365).where(o,0).where(alive(p))
    def rr(p,v): r=run(p,state(p.yb,p.rf).shift(1).fillna(0),v); a_=run(p,p.yb.notna().astype(float).shift(1).fillna(0),v); o=(a_.held.shift(1)>0)&(r.held.shift(1)==0); return p.x.where(o,0).fillna(0).where(alive(p))
    show('(c) twin while rule is out, as quoted',pool(D,MAIN,q)[0]); show('(c) twin while rule is out, as earned before cost',pool(D,MAIN,rr)[0])
    pd.DataFrame(dict(rule=ru,always=al,plain=pl,share=hs)).dropna().round(7).to_csv('/home/user/mint/research/solve/quoted/daily_main.csv')
    print('\nTEST 2 account'); acc=0; det=[]
    for v,M in(('bn',B|{'ETH':['bn']}),('kr',K|{'ETH':['kr']}),('drb',{'ETH':['drb']})):
        x,_=pool(D,M,part('rule')); h,_=pool(D,M,share()); dd=pd.Series(np.r_[0,np.diff(x.index.values).astype('timedelta64[D]').astype(int)],x.index); z=.02*(x-h.shift(1).fillna(0)*.019*dd/365); acc=z.reindex(ix).fillna(0)+acc; det.append((v,round(E2(.02*x.dropna())[0],3)))
    show('account, 2% at each of three, after failures',acc); show('   since 2022',acc['2022':]); print(det,'points above bills needed on 6%% of the account for .5: %.1f'%(.5/.06))
