"""Tables of the fill study. usage: fillrep.py b [o a]"""
from port import *
import warnings;warnings.filterwarnings('ignore')
def netm(r,k):
    c=(np.where(r.taker>0,.0025,.001)+.001) if k in 'bc' else (np.where(r.taker>0,.0005,.0002)+.0005)      # real fees only: the spread is already in the real sale price
    return r.px/r.e-1-c
def Mn(x,d):
    b,s=cl(x,np.ones((len(x),1)),d);return f'{100*b[0]:.2f} ({100*s[0]:.2f})'
O={}
for k in sys.argv[1:]:
    R=pd.read_parquet(R3+f'fs_{k}.parquet').drop_duplicates(['sym','ts','model','size']).rename(columns={'b5_x':'b5','b1_x':'b1'});R['d']=R.ts//86400000;R['w']=.10/np.maximum(100,R.nset);R['net']=netm(R,k);R['x']=(R.w*R.frac*R.net).fillna(0);e=R[(R.model=='E')&(R['size']==1000)].copy();n=len(e);y0='2018-01-01' if k=='b' else '2023-01-01'
    print(f'\n== {k}: {n} touched orders with trades on file')
    f=e[e.through<-.001];print(' bar rule fills',len(f),'| price stayed at or below our level, seconds in the first minute: median',f.sec60.median(),'quarter',f.sec60.quantile(.25),'| within 5 minutes median',f.sec300.median(),'| first trade below after s: median',f.sec_first.median())
    print(' dollars traded strictly below our price in that minute: 5, 10, 25, 50%',f.usd_below.quantile([.05,.1,.25,.5]).round(0).tolist(),'share under $1,000',round((f.usd_below<1000).mean(),3),'under $10,000',round((f.usd_below<10000).mean(),3))
    print(' by year share with under $1,000 below:',f.groupby(f.m.str[:4])['usd_below'].apply(lambda v:round((v<1000).mean(),2)).to_dict())
    for (m,sz),q in R.groupby(['model','size']):
        y1='2023-01-01' if m[0]=='Q' else y0;s=st(ser(q.ts,q.x),y1);z=q[q.frac>0];sub=e if len(q)==n else e.merge(q[['sym','ts']],on=['sym','ts']);b=st(ser(sub.ts,sub.x),y1)['pts'];O[f'{k} {m} {sz}']=dict(n=len(q),fill=q.frac.mean(),net=float(100*np.average(z.net,weights=z.frac)) if len(z) else None,pts=s['pts'],se=s['se'],E_same=b);print(f"  {m:12s} ${sz:<6d} orders {len(q):5d} filled {q.frac.mean():.2f} full {(q.frac>.999).mean():.2f} net {Mn(z.net,z.d) if len(z)>9 else '-':12s} taker {z.taker.mean():.2f} | points {s['pts']:.2f} ({s['se']:.2f}); same orders under E {b:.2f}")
    # who misses out: profit of orders the harder models miss
    for m in('Q1','Q2','Q5','E d5','E d60','Q1 unscaled'):
        q=R[(R.model==m)][['sym','ts','frac']].merge(e.drop(columns='frac').rename(columns={'net':'n0'}),on=['sym','ts'])
        if len(q)<20: continue
        a,b=q[q.frac>.5],q[q.frac<=.5]
        if len(b)>9 and len(a)>9: print(f'  {m}: orders filled earn {Mn(a.n0.dropna(),a.d[a.n0.notna()])} under E, orders missed {Mn(b.n0.dropna(),b.d[b.n0.notna()])}; missed {len(b)}')
    # book
    q=e.dropna(subset=['Q0']);
    if len(q)>20:
        print(' displayed bids down to our price at placement, contract book ($): 10, 50, 90%',q.Q0.quantile([.1,.5,.9]).round(0).tolist(),'| sold below our price / that queue: median',round((q.usd_below/(q.Q0*q.sc)).median(),2));z=q.dropna(subset=['b5in']);print(f' bids within 5%: in or just after the crash minute / before: median {(z.b5in/z.b5).median():.2f}; within 1%: {(z.b1in/z.b1).median():.2f}; orders {len(z)}')
    # adverse selection against depth reached and time below
    for v,cuts in(('sec60',[-1,1,5,15,30,60.1]),('usd_below',[-1,1e3,1e4,1e5,1e6,1e12])):
        print('  by',v,{f'<{cuts[i+1]:g}':(int(((e[v]>cuts[i])&(e[v]<=cuts[i+1])).sum()),Mn(e.net[(e[v]>cuts[i])&(e[v]<=cuts[i+1])].dropna(),e.d[(e[v]>cuts[i])&(e[v]<=cuts[i+1])&e.net.notna()]) if ((e[v]>cuts[i])&(e[v]<=cuts[i+1])&e.net.notna()).sum()>9 else '-') for i in range(len(cuts)-1)})
    # stress
    s0=e.set_index(['sym','ts']);c=e.groupby('ts').ts.transform('size');rng=np.random.default_rng(5)
    for lab,keep in [('no fills in minutes with 20 or more',c<20),('no fills in the 20 fullest minutes',~e.ts.isin(e.groupby('ts').size().nlargest(20).index))]+[(f'{p}% of winners missed',(e.net<0)|(rng.random(n)>p/100)) for p in(30,50,70)]:
        s=st(ser(e.ts[keep],e.x[keep]),y0);O[f'{k} {lab}']=s;print(f"  stress {lab:38s} {s['pts']:.2f} ({s['se']:.2f})")
json.dump(O,open(O3+'fills_'+''.join(sys.argv[1:])+'.json','w'),indent=1,default=float)
