"""Controls and stresses on kept trades of one rule. usage: t4.py FROM TO variant exit"""
import sys;from t3 import *
from an import HALF
def extra(g):
    """for every fill: Bitcoin, ether, equal-weight universe over the same window from the next open; random-time copies of the same coin and length; hedge late"""
    R=[];rng=np.random.default_rng(11);g=g.assign(m=pd.to_datetime(g.ts,unit='ms').dt.strftime('%Y-%m'))
    for m,q in g.groupby('m',sort=True):
        d=load(m);O=d['Z'][:,:,0];n=d['n'];ix={s:i for i,s in enumerate(d['S'])};bo=ffill(O[ix['BTCUSDT']]);eo=ffill(O[ix['ETHUSDT']]);T=O.shape[1]-1
        t=np.minimum(((q.ts.values-d['t0'])//60000).astype(int)+1,T);x=np.minimum(((q.tx.values-d['t0'])//60000).astype(int),T);q=q.copy()
        q['b_alone']=bo[x]/bo[t]-1;q['e_alone']=eo[x]/eo[t]-1
        with np.errstate(all='ignore'): q['ew']=[np.nanmean(O[:n,b]/O[:n,a]-1) for a,b in zip(t,x)];q['med']=[np.nanmedian(O[:n,b]/O[:n,a]-1) for a,b in zip(t,x)]
        for k in(2,5):
            z=np.minimum(t+k-1,T);i=np.array([ix[y] for y in q.sym]);q[f'dl{k}']=np.where(x>z,O[i,x]/O[i,z]-1-(bo[x]/bo[z]-1),np.nan)
        for j in range(10):
            h=x-t;a=rng.integers(d['a'],d['b'],len(q));b=np.minimum(a+h,T);i=np.array([ix[s] for s in q.sym]);q[f'rnd{j}']=O[i,b]/O[i,a]-1-(bo[b]/bo[a]-1)
        R.append(q)
    return pd.concat(R)
def book2(r,n,w,cap,S0,E0):
    """cap checked only at the start of each minute: every order hit inside the minute fills"""
    r=r.assign(n=np.asarray(n)).sort_values(['ts','sym']);import heapq;op=[];tot=0;keep=[];mx=0
    for ts,z in r.groupby('ts',sort=True):
        while op and op[0][0]<=ts: tot-=heapq.heappop(op)[1]
        ok=tot+w<=cap+1e-12;keep+= [ok]*len(z)
        if ok:
            for tx in z.tx: heapq.heappush(op,(tx,w));tot+=w
        mx=max(mx,tot)
    k=r[np.array(keep)];return k,(k.n*w).groupby(pd.to_datetime(k.tx,unit='ms').dt.floor('D')).sum().reindex(pd.date_range(S0,E0),fill_value=0.),mx
def allrows(g,S0,E0,w=.005,cap=.10):
    f=lambda n,r=g:book(r,n,w=w,cap=cap,start=S0,end=E0)
    k0,s0=f(net(g));show('BASE resting order, BTC hedge',s0,k0)
    k,s=f(net(g,mult=2));show('double cost',s,k)
    k,s=f(net(g,'btc5'));show('hedge 5 minutes late',s,k)
    k,s=f(net(g,None));show('no hedge',s,k);k,s=f(net(g,'own'));show('own index as hedge (not tradable without coin)',s,k)
    lt=lambda mu:g.late-g.btc-mu*(2*(.0005+HALF)+.0012)
    kl,sl=f(lt(1));show('TAKER at the open after the fill minute',sl,kl);k,s=f(lt(2));show('  taker, double cost',s,k)
    k,s,mx=book2(g,net(g),w,cap,S0,E0);show(f'no cancel inside the minute (peak {mx:.2f})',s,k)
    rng=np.random.default_rng(5);S=[]
    for j in range(20):
        z=g[(net(g)<0)|(rng.random(len(g))>.3)];k,s=book(z,net(z),w=w,cap=cap,start=S0,end=E0);S.append(s)
    show('30% of winning fills missed (mean of 20)',sum(S)/20,None)
    e=extra(k0);dly=lambda n:(pd.Series(np.asarray(n)*w).groupby(pd.to_datetime(e.tx,unit='ms').dt.floor('D').values).sum()).reindex(s0.index,fill_value=0.)
    show('BTC alone, same moments and money, .1% cost',dly(e.b_alone-.0012),None);show('ETH alone',dly(e.e_alone-.0012),None)
    show('whole universe equal weight, less BTC, .34%',dly(e.ew-e.b_alone-.0032),None);show('whole universe, no hedge',dly(e.ew-.002),None)
    c=dly(e.late-(e.ew));show('chosen coin less universe, no cost',c,None)
    show('random times, same coin and length (10 copies)',sum(dly(e[f'rnd{j}']-(net(e)*0+.0034)) for j in range(10))/10,None)
    return k0,s0,kl,sl
if __name__=='__main__':
    a,b,v,ex=sys.argv[1:5];S0,E0=pd.Timestamp(a+'-01'),pd.Period(b).end_time.floor('D');print('\n==',a,b,v,ex)
    allrows(G(v,ex,a,b),S0,E0)
