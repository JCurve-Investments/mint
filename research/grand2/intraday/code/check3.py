"""Resting-order engine replayed in plain Python as a cash ledger in units, bars read straight from the panel. One month at a time, starting flat."""
from adapt import *
R={};T=atgt(24,12,.3,None,'rank',0);f0=pd.read_parquet(D+'fund/funding.parquet')
for m in ('2021-09','2023-03','2024-10','2025-02'):
    o=mrun([m],T,band=1.);d=get(m);sy=list(d['syms']);p=pd.read_parquet(D+f'panel/{m}.parquet');G=lambda c:p.pivot(index='ts',columns='sym',values=c)[sy]
    c=G('close').ffill().to_numpy(float);lo=G('low').to_numpy(float);hi=G('high').to_numpy(float);q=np.nan_to_num(G('qvol').to_numpy(float));T_=len(c);W=T(m,d);N=len(sy);half=d['half'];b=1/N
    t0=int(pd.Timestamp(m+'-01').timestamp());cash=0.;fee=0.
    for j in range(N):
        g=f0[f0.sym==sy[j]];st={int(round((x/1000-t0)/300)):r for x,r in zip(g.ms,g.rate)};u=0.
        for k in range(len(W)):
            a=12*k;e=min(a+12,T_-1);pos=u*c[a,j] if u else 0.;gap=W[k,j]-pos;x=0.
            if d['can'][k,j] and gap==gap and abs(gap)>b: x=gap-b*np.sign(gap)
            lim=c[a,j]*(1-np.sign(x)*half[j])
            for i in range(a+1,e+1):
                if i in st and u: cash-=u*c[i-1,j]*st[i]
                if x and q[i,j]>0 and ((x>0 and lo[i,j]<lim) or (x<0 and hi[i,j]>lim)):
                    # engine books an order as x dollars at the close of the fill bar gained from the limit
                    u+=x/c[i,j] if False else x/lim;cash-=x;fee+=abs(x)*.0002;x=0.
        cash+=u*c[-1,j] if u else 0.
    R[m]=dict(ledger_net=round((cash-fee)*100,3),engine_net=round(float(o.n.sum()*100),3))
print(R);json.dump(R,open(OUT+'ledger_check_resting.json','w'),indent=1)
