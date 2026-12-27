"""Round 3, taker version: exits and which coins when more than the cap want in"""
from t3 import *;from an import HALF
lt=lambda g,mu=1:g.late-g.btc-mu*(2*(.0005+HALF)+.0012)
A=json.load(open('/home/user/w/data/r2/intraday/universe.json'));RK={(m,u[0]):u[2] for m in A for u in A[m]}
if __name__=='__main__':
    for a,b in(('2020-02','2022-12'),('2023-01','2023-12')):
        S0,E0=pd.Timestamp(a+'-01'),pd.Period(b).end_time.floor('D');print('\n==',a,b)
        for v in('A0.03|br25live','A0.05|br25live','A0.08|br25live','B0.03|br25live','A0.05|c60','A0.05|br50live'):
            for ex in('m15','h1','h4','h12','h24','half4h'):
                g=G(v,ex,a,b);k,s=book(g,lt(g),start=S0,end=E0);show(f'{v} {ex}',s,k)
        g=G('A0.05|br25live','half4h',a,b).reset_index(drop=True);g['rk']=[RK.get((m,s),999) for m,s in zip(pd.to_datetime(g.ts,unit='ms').dt.strftime('%Y-%m'),g.sym)]
        g['now']=g.e*(1+g.mark);real=g.sym.copy();rng=np.random.default_rng(1)
        for n,key in(('random',rng.random(len(g))),('most traded first',g.rk),('least traded first',-g.rk),('deepest fall first',g.mark),('shallowest first',-g.mark),('largest 60 min fall first',g.c60),('calm coins first',g.sig),('wild coins first',-g.sig)):
            q=g.copy();q['sym']=pd.Series(key).rank(method='first');k,s=book(q,lt(q),start=S0,end=E0);show('order of coins: '+n,s,k)
