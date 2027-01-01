"""M4: dollar- and coin-margined contract with the same delivery hour. Signal 01:00, trade 02:00, hold to delivery 08:00."""
from m2 import *
import m2
def go(h,a,b,c=.0005,late=0):
    o=[]
    for coin in('BTC','ETH'):
        p1u,p2u,_=m2.D['um'];p1c,p2c,_=m2.D['cm']
        for s in [s for s in p1u if s.startswith(coin+'USDT_')]:
            e=s[-6:]; k=coin+'USD_'+e; x=pd.to_datetime('20'+e)
            if k not in p1c or not(a<=str(x.date())<=b): continue
            g1=np.log(p1u[s]/p1c[k]).dropna(); g2=np.log(p2u[s]/p2c[k]).dropna(); g1=g1[(x-g1.index).days>=14]; g1=g1[(x-g1.index).days<=120]; T=(x-g1.index).days+7/24; z=g1[(abs(g1)*365/T>h)&(abs(g1)>.002)]
            if not len(z): o.append((coin,e,None,0,0,0,abs(g1).mean()*100)); continue
            d=z.index[0]; d2=d
            if d2 not in g2.index: continue
            q=np.sign(g1[d]); en=q*g2[d2]; w=-(q*(g2[d2:]-g2[d2])).iloc[1:]; T=(x-d).days; t=tb.asof(d)/365
            o.append((coin,e,d.date(),en*100,(en-2*c-.0003-T*t)*100,w.min()*100,T))   # both legs 50% margin = one full notional at the exchange
    return pd.DataFrame(o,columns='coin e day entry_gap net worst T'.split())
if __name__=='__main__':
    for k in('um','cm'): m2.D[k]=load(k)
    u,c=m2.D['um'][1],m2.D['cm'][1]; G=pd.concat({s:np.log(u[s]/c[s.replace('USDT_','USD_')]) for s in u if '_' in s and s.replace('USDT_','USD_') in c},axis=1)
    g=G[:'2022-12-31'].stack(); print('dev gap %% mean abs %.2f sd %.2f; last day gap mean abs %.3f'%(100*g.abs().mean(),100*g.std(),100*pd.Series([G[s].dropna().iloc[-1] for s in G if s[-6:]<'230101']).abs().mean()))
    for h in(.04,.08): r=go(h,'2021','2022-12-31'); n=r.dropna(subset=['day']); print('dev h',h,'trades',len(n),'of',len(r),'mean net %% %.2f (%.2f)'%(n.net.mean(),n.net.std()/max(len(n),1)**.5)); print(r.round(2).to_string())
