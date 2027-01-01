from coins import *
from scipy.stats import norm
U='ltc doge bch bsv btg dash dcr dgb vtc xvg zec ada'.split(); AC='eth etc xrp xlm'.split(); BIG='ltc doge bch dash zec eth etc xrp'.split()
cal=pd.date_range('2013-01-01','2022-06-18')
D={a:coin(a) for a in U+AC+['btc']}; LP={a:np.log(d.PriceUSD) for a,d in D.items()}; WB=zlog(obm('spent_value_ge365d_btc'),obm('supply_btc'))
P={k:{a:proxy(d,k) for a,d in D.items()} for k in('P1','P2')}
def z2(a,c): d=D[a]; return z365((d[c].diff(7)-d.SplyCur.diff(7))/d.SplyCur)
def young(a): return z365(np.log(D[a].SplyAct7d/D[a].SplyCur))
def build(coins,sig,h=5,net=False,extra=None):
    o={}
    for a in coins:
        lp=LP[a]; y=lp.shift(-h)-lp
        if net: y=y-(LP['btc'].shift(-h)-LP['btc']).reindex(y.index)
        q=dict(x=sig(a).shift(1),y=y,c=lp.diff(30))
        if extra: q.update(extra(a))
        q=pd.DataFrame(q).reindex(cal); 
        if q.dropna().shape[0]>=365: o[a]=q
    return o
def pooled(o,sh=0,idx=None,per=False):
    ls,ns={}, {}
    for a,q in o.items():
        v=q.values.copy() if sh==0 else np.column_stack([np.roll(q.values[:,0],sh),q.values[:,1:]])
        if idx is not None: v=v[idx]
        v=v[~np.isnan(v).any(1)]
        if len(v)<300: continue
        ls[a]=plink(v[:,0],v[:,1],v[:,2:]); ns[a]=len(v)
    w=np.array(list(ns.values())); m=np.average(list(ls.values()),weights=w)
    return (m,ls,ns) if per else m
def run(name,o,B=300,step=9,exp=.07,show=False):
    m,l,n=pooled(o,per=True); T=len(cal); s=np.array([pooled(o,k) for k in range(60,T-59,step)]); rng=np.random.default_rng(3)
    b=np.array([pooled(o,idx=blocks(T,60,rng)) for _ in range(B)]); se=max(s.std(),b.std())
    print(f'{name:44s} {m:+.4f} se shift {s.std():.4f} block {b.std():.4f} t {m/se:+.2f} p2 {(1+(abs(s)>=abs(m)).sum())/(1+len(s)):.3f} coins {len(l)} days {sum(n.values())} power@.07 {norm.sf(1.96-exp/se):.2f} t vs .07 {(m-exp)/se:+.2f}',flush=True)
    if show: print('   ',{a:(round(float(l[a]),3),n[a]) for a in l})
    return m,se
p1=lambda a:P['P1'][a]
if __name__=='__main__':
    run('MAIN A 12 coins, own move',build(U,p1),1000,3,show=True); run('MAIN B less Bitcoin',build(U,p1,net=True),1000,3,show=True)
