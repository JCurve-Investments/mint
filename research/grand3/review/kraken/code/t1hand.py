"""T1 by hand on a few coins: signal from raw closes, sign of the position, next-day gain, funding, cost."""
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/home/user/w/r/research/grand3/reopened/code')
import numpy as np,pandas as pd
import t1
c,r,F,mem,full,hb=t1.load();S=t1.score(full);C=t1.calls(S).reindex(c.index);P,H,n=t1.book(C,r,F,mem,hb)
for k in('ETHUSDT','SOLUSDT','DOGEUSDT','XRPUSDT','LINKUSDT'):
    p=full[k];lr=np.log(p).diff();bad=0;m=0;al=[]
    for d in pd.date_range('2022-01-03','2025-06-23',freq='7D'):
        sd=lr[:d].tail(60).std();z=np.mean([np.clip(np.log(p[d]/p[d-pd.Timedelta(days=q)])/(sd*q**.5),-3,3) for q in(28,91,182)]);hist=S[k][:d-pd.Timedelta(days=1)].abs().dropna();call=np.sign(z) if abs(z)>=hist.quantile(.4) else 0.
        if not mem[k][d]: call=0.
        h=H[k][d+pd.Timedelta(days=1)];m+=1;bad+=np.sign(h)!=call
        al.append(call*(c[k][min(d+pd.Timedelta(days=7),c.index[-1])]/c[k][d]-1))
    w=H[k]['2022':];g=(w*r[k]['2022':]).sum()*100;fu=-(w*F[k]['2022':]).sum()*100;co=(H[k].diff().abs()*(.0005+hb[k]))['2022':].sum()*100
    print(k,'Mondays',m,'sign differs',bad,'own weekly mean gain at size 1, %',round(100*np.mean(al),2),'book: price',round(g,2),'funding',round(fu,2),'cost',round(co,3),'turnover',round(float(H[k].diff().abs()['2022':].sum()),2),'half spread bp',round(1e4*float(hb[k]['2022':].mean()),2),'yearly funding rate',round(100*float(F[k]['2022':].mean()*365),1))
x=P[1]['2022':];print('book Sharpe',round(x.mean()/x.std()*365**.5,2));g=(H*(r.fillna(0)-F)).sum(axis=1)-(H.diff().abs()*(.0005+hb.reindex(columns=H.columns))).sum(axis=1);print('rebuilt equal',float((g['2022':]-x).abs().max()))
