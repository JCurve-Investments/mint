import sys,time; sys.path[:0]=['/home/user/exam6','/home/user/mint/research/engines']
import numpy as np,pandas as pd,spec,exam6,real
def desc(W,skip=True):
    k=spec.PPD[W['asset']]; q=W['p'][::k]; r=np.diff(np.log(q)); v=spec.evol(q)[:-1]; j=W['S0'] or 100; z=(np.diff(q)/q[:-1]/v)[j:]; r=r[j:]; a=np.abs(r); y=spec.YR[W['asset']]
    L=int(round(30*(1 if k==4 else 252/365))); m=(np.log(q[L:])-np.log(q[:-L])); vv=v[L-1:]; t=np.abs(m/(vv*L**.5))[j:]; w=(np.minimum(1,W['p'][1:]/W['p'][:-1])-W['lo'])/np.repeat(v,k); w=w[j*k:]
    ac=lambda n: np.corrcoef(np.minimum(a,4*a.mean())[n:],np.minimum(a,4*a.mean())[:-n])[0,1]
    return [100*r.std()*y**.5,100*r.mean()*y,pd.Series(r).kurt(),z.min(),z.max(),ac(1),ac(20),(t>1).mean(),np.percentile(w,50),np.percentile(w,99)]
C=['vol','drift','kurt','worst','best','ac1','ac20','trend','w50','w99','E1','E1f','hold','holdf']
def perf(W):
    S,V=spec.weights(W); o=[]
    for s in('E1','hold'): D=spec.one(W,S[s],V)[0][W['S0'] or (95 if W['asset']=='btc' else 200):]; o+=[spec.cagr(D,spec.YR[W['asset']]),spec.fall(D)]
    return o
if __name__=='__main__':
    H=int(sys.argv[1]); R=[]; sel=sys.argv[2:] or exam6.WORLDS; exam6.make('b_o1',0)
    for w in ('real_btc','real_gold'):
        W=real.btc() if w=='real_btc' else real.gold(); D=int(3*spec.YR[W['asset']]); k=spec.PPD[W['asset']]; o=[]
        for t in range(0 if k==1 else 77,len(W['ir'])-D-int(D*.37),D//4):
            n=D+int(D*.37); X={**W,**{x:W[x][t*k:(t+n)*k] for x in('lo','hurt','stop')},'p':W['p'][t*k:(t+n)*k+1],'ir':W['ir'][t:t+n],'fund':W['fund'][t:t+n],'S0':n-D}; o.append(desc(X)+perf(X))
        R.append([w,0]+list(np.median(o,0)))
    for w in sel:
        o=[];T=0
        for h in range(H):
            t=time.perf_counter(); W=exam6.make(w,h); T+=time.perf_counter()-t; k=spec.PPD[W['asset']]; B=len(W['lo'])
            r=W['p'][1:]/W['p'][:-1]; assert len(W['p'])==B+1==k*exam6.DD[w[0]]+1 and (W['lo']<=np.minimum(1,r)).all() and (W['lo']>0).all() and all(np.isfinite(W[x]).all() for x in('p','lo','ir','fund','hurt')) and W['hurt'].min()>=1 and len(W['ir'])==len(W['fund'])==B//k and len(W['stop'])==len(W['hurt'])==B and W['p'].min()>0 and (not W['fail'] or 0<=W['fail'][0]<B),w
            o.append(desc(W)+perf(W))
        R.append([w,1000*T/H]+list(np.median(o,0)))
    print(pd.DataFrame(R,columns=['w','ms']+C).round(2).to_string())
