"""My own book and MINT test. asrun = weight uses clue to D-1 and the swing INCLUDING day D, earns day D. fixed = weight set at end of D-1 from clue to D-2 (one full day late) and swing to D-1."""
from lib import *
A='/home/user/mint/research/doors/coins/'
def G(f): x=pd.read_csv(A+f,index_col=0,parse_dates=True);return x[[c for c in x]].copy()
g=G('flows.csv');h=G('flows2.csv');s=lambda x,k:x[[c for c in x if c.startswith(k+'_')]].sum(axis=1)
m=pd.read_csv('my_flows.csv',index_col=0,parse_dates=True);my=lambda k:m[[k+str(b) for b in range(3)]].sum(axis=1)
C={'C4 S':W(s(g,'S')),'C7 P':W(s(h,'P')),'Q':W(s(h,'Q')),'my DEL':W(my('del')),'my MOV':W(my('mov')),'T5':W(obm('spent_value_ge365d_btc.csv'))}
R=P.PriceUSD.pct_change();sd=lp.diff().rolling(60).std()
b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True);q=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True)
ix=b.index.union(q.index);tb=b.tb.reindex(ix).ffill();MN=(b.e1.reindex(ix).fillna(0)+q.e1.reindex(ix).fillna(0))/2-tb.fillna(0)
def book(w,lag,slag,c):
    p=((w.shift(lag)/2).clip(-1,1).rolling(5).mean()*.4/365**.5/sd.shift(slag)).clip(-1,1).fillna(0);return p*R-c*p.diff().abs()-1e-4*p.abs()
rng=np.random.default_rng(9)
def bse(d,k=60):
    n=len(d);ii=rng.integers(0,n,(2000,n//k+1));cs=np.r_[0,np.cumsum(np.r_[d,d])];return ((cs[ii+k]-cs[ii]).mean(1)/k).std()
for nm,w in C.items():
    for lab,l,sl in(('asrun',1,0),('fixed',2,1)):
        for c in(5e-4,1e-3):
            o=[]
            for a,z in(('2015-10-01','2018-12-31'),('2019-01-01','2025-06-30')):
                e=MN[a:z];x=book(w,l,sl,c).reindex(e.index).fillna(0);n=e+.25*e.std()/x.std()*x;n=n*e.std()/n.std();d=(n-e).values*36500
                o.append(f'{a[:4]} Sharpe {x.mean()/x.std()*365**.5:+.2f} ({bse(x.values/x.std())*365**.5:.2f}) MINT {d.mean():+.2f} ({bse(d):.2f})')
            print(f'{nm:7s}{lab} {c*1e4:.0f}bp',' | '.join(o))
# zero-day floor of 1 BTC for the 3+ year clues
def W1(x):
    w=np.log((x.reindex(P.index).rolling(7).sum()+1)/sup);return ((w-w.rolling(365).mean())/w.rolling(365).std()).clip(-3,3)
q3=dict(C3=W1(g[['S_3-5','S_5+']].sum(axis=1)),D3=W1(m.del1+m.del2),M3=W1(m.mov1+m.mov2),D=W1(my('del')),M=W1(my('mov')))
for w in('13-18','19-25','all'):
    d=prep(q3,5,w);e,a,bb,n=link(d,list(q3),[(0,[]),(1,[]),(2,[]),(1,[2]),(3,[]),(4,[]),(3,[4]),(4,[3])],nb=1200);print('floor 1 BTC',w,n,' | '.join(f'{k} {x:+.3f} ({max(y,z):.3f})' for k,x,y,z in zip(['C3','D3','M3','D3|M3','DEL','MOV','DEL|M','MOV|D'],e,a,bb)))
# Holm
from scipy.stats import norm
def holm(t):
    p={k:2*norm.sf(abs(a/b)) for k,(a,b) in t.items()};o=sorted(p,key=p.get);r=0
    for i,k in enumerate(o): r=max(r,min(1,(len(o)-i)*p[k]));print(f'  {k} p {p[k]:.3f} Holm {r:.2f}')
print('Holm, late part, author numbers');holm(dict(C1=(-.010,.041),C2=(-.001,.036),C3=(.047,.042),C4=(-1.18,1.25),C5=(.056,.038),C6=(.010,.040),C7=(-.04,1.11)))
