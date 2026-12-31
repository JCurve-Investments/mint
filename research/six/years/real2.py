import real_test as r; from real_test import *
P0=[load(phase(h)) for h in range(6)]
F={'SPLIT .23/.41':dict(btc=.23,gold=.41),'SPLIT + crash':dict(btc=.23,gold=.41,crash=.1),'fused .52':RIV,'fused .52 + crash':dict(RIV,crash=.1),'fused .42 + shares .21':dict(btc=.21,gold=.21,shares=.21),'MIX no funds':dict(btc=.23,gold=.23,crash=.1,dips=.1,carry=.1),'MIX':MIX}
for lab,a,z in(('2015-19',A,'2019-12-31'),('2020-25',"2020-01-01",Z)):
    R={}
    for n,w in F.items():
        q=[];G=[];xs=[];ys=[]
        for X1 in P0:
            X=X1[a:z]; m=X.crash.mean()*36500; r.CR=.56/m if m>.56 else 1.
            x=account(X,w,1); y=account(X,RIV,1); q.append(meas(x,X.tb)); G.append(gain(x,y,X.tb,100)[0]); xs.append(x.values); ys.append(y.values)
        t=pd.DataFrame(q).mean(); t['gain'],t['err']=np.mean(G),gain(pd.Series(np.mean(xs,0)),pd.Series(np.mean(ys,0)),pd.Series(X.tb.values))[1]; R[n]=t
    d=pd.DataFrame(R).round(1); print(lab);print(d.to_string()); d.to_csv(f'out_real2_{lab}.csv')
X=P0[0]; c=pd.read_csv(H+'bottle2/base_gold.csv',index_col=0,parse_dates=True); pr=c.close.shift(-1)/c.close-1; late=((c.held.shift(1)-c.held)*pr).reindex(X.index).fillna(0); print('gold one day late, points a year on the gold half',round(late['2015-10':].mean()*36500,2),round(late['2020':].mean()*36500,2))
# where the MIX fell in 2020
X=P0[0]; v=X['2020-02-15':'2020-04-15']; q=pd.DataFrame({'fused .46':.23*(v.g_btc+v.g_gold),'dips':.1*v.dips,'carry':.1*v.carry,'merger':.1*v.merger,'float':.2*v.float}); s=(1+q.sum(axis=1)).cumprod(); lo=s.idxmin(); hi=s[:lo].idxmax(); print(hi,lo,(100*q[hi:lo][1:].sum()).round(2).to_dict())
# gold plan sensitivity and MIX with incomes in the panic removed
from sim import *
import lib,sim
X=load()
for g in(.045,.06):
    old=lib.calib; sim.calib=lambda X,sd=5.8,g=g:old(X,gold=g,sd=sd); W=World(X,N=8000)
    for n,(a,b) in {'split':(.23,.41),'fused .52':(.26,.26),'fused .50':(.25,.25)}.items(): k=show(stats(W.run(a,b))); print('gold plan',g,n,{q:round(k[q],1) for q in('ret','lose','fall','fall20')})
    sim.calib=old
