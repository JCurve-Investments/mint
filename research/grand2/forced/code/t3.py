"""Round 2: sizing and layers against the worst cascades; which events lose. Design and 2023."""
from port import *;from an import net
def G(v,ex,a,b,s=1.0): return pd.concat([pd.read_parquet(RUN+f'g/{m}.parquet',filters=[('v','==',v),('ex','==',ex),('s','==',s)]) for m in sorted(U) if a<=m<=b])
def show(n,sr,k): q=stat(sr,k);print(f'{n:46s}',{x:round(float(y),2) for x,y in q.items() if y is not None and x in('pts','sharpe','t_day','t_month','dd','worst','no5','days','fills','fillavg')},flush=True)
if __name__=='__main__':
    for a,b in(('2020-02','2022-12'),('2023-01','2023-12')):
        S0,E0=pd.Timestamp(a+'-01'),pd.Period(b).end_time.floor('D');print('\n==',a,b);g={}
        for v in('A0.05|br25live','A0.08|br25live','A0.03|br25live'):
            g[v]=G(v,'half4h',a,b);
        for v in g:
            for w,cap in((.005,.1),(.005,.05),(.0025,.05),(.0025,.1),(.001,.1)):
                k,s=book(g[v],net(g[v]),w=w,cap=cap,start=S0,end=E0);show(f'{v} w{w} cap{cap}',s,k)
                if v=='A0.05|br25live' and w==.005 and cap==.1:
                    for d,x in list(s.nsmallest(5).items())+list(s.nlargest(5).items()):
                        z=k[pd.to_datetime(k.tx,unit='ms').dt.floor('D')==d];print('   ',d.date(),round(100*x,2),'fills',len(z),'avg',round(100*z.n.mean(),1),'worst',z.sym[z.n.idxmin()] if z.index.is_unique else '',round(100*z.n.min(),1),'btc hour before',round(100*z.b60.mean(),1))
        k1,s1=book(g['A0.05|br25live'],net(g['A0.05|br25live']),w=.0025,cap=.05,start=S0,end=E0);k2,s2=book(g['A0.08|br25live'],net(g['A0.08|br25live']),w=.0025,cap=.05,start=S0,end=E0);show('two layers 5% and 8%, .25% each, cap 5+5',s1+s2,pd.concat([k1,k2]))
        k1,s1=book(g['A0.05|br25live'],net(g['A0.05|br25live']),w=.0025,cap=.03,start=S0,end=E0);k2,s2=book(g['A0.08|br25live'],net(g['A0.08|br25live']),w=.005,cap=.07,start=S0,end=E0);show('two layers .25% cap 3 + .5% cap 7',s1+s2,pd.concat([k1,k2]))
