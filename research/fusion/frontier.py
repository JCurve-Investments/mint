"""Return against fall by size, and years, real past and worlds. python3 -B frontier.py"""
from past4 import *
N={k:CANDS[k] for k in('X0','X1','H2','H5')}; M=world(); c={}; out=[]
for a in('2015-10-01','2020-01-01'):
    on=win(a); ir=M.ir[on]
    for q,s in N.items():
        r,l,e=account(M,X,s,c)
        for k in(1,.85,.7,.55,.4,.3,.2,.1):
            x=ir+k*(r[on]-ir); t=tidy(x,k*l[on],ir,e); out.append(dict(start=a[:4],name=q,size=k)|{z:t[z] for z in('ret','fall','infall','wyear','lossy','sharpe','sortino','under')})
        lo,hi=.01,1.
        for _ in range(30): m_=(lo+hi)/2; lo,hi=(m_,hi) if fall(ir+m_*(r[on]-ir))<1 else (lo,m_)
        x=ir+lo*(r[on]-ir); out.append(dict(start=a[:4],name=q,size=round(lo,3),ret=cagr(x),fall=fall(x)))
T=pd.DataFrame(out); T.to_csv('out/frontier.csv',index=False,float_format='%.3f'); print(T.round(2).to_string(index=False))
for q,s in N.items():
    r=pd.Series(account(M,X,s,c)[0],RD); print(q,{y:round(100*((1+g).prod()-1),1) for y,g in r['2015-10-01':'2025-06-26'].groupby(lambda t:t.year)})
    y=np.convolve(np.log1p(r['2015-10-01':'2025-06-26'].values),np.ones(365),'valid'); print('   share of all 365-day spans below zero %',round(100*(y<0).mean(),1),'worst',round(100*np.expm1(y.min()),1))
# crash orders: what does the account keep if one part is changed on E1
E=dict(CANDS['H2']); P_={'as is':{},'one length (30)':dict(looks=(30,)),'no gentler entry':dict(G=0.),'fixed size':dict(vol=0.),'no brake':dict(brake=9.),'no 200-day rule':dict(ma=0.),'no crash orders':dict(crash=0.),'no gold half':dict(nog=True),'no trend signal':dict(sig=0.),'half through funds':dict(home=.5),'all through funds':dict(home=0.),'CORE frame with reserve':dict(frame=.6,res=.2),'CORE frame, reserve in T-bills':dict(frame=.6)}
o=[]
for n,z in P_.items():
    row=dict(part=n)
    for a in('2015-10-01','2020-01-01'):
        R=[]
        for s in range(6):
            Ms=world(s); cc={}; on=win(a); b=account(Ms,X,E,cc)[0][on]; x=account(Ms,X,dict(E)|z,cc)[0][on]; R.append((cagr(x)-cagr(b),fall(x)-fall(b),cagr(x)-cagr(eq(x,b,Ms.ir[on])[0])))
        row|={f'{a[:4]} {k}':v for k,v in zip(('return','fall','less E1 at its swing'),np.mean(R,0))}
    o.append(row)
O=pd.DataFrame(o); O.to_csv('out/parts_E1.csv',index=False,float_format='%.3f'); print(O.round(2).to_string(index=False))
