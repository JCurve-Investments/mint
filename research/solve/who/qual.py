"""Sorting check, no price: my flows against CoinMetrics' (revised) labels, used only to judge the sorting."""
import numpy as np,pandas as pd,sys
z=np.load(sys.argv[1]); D=pd.date_range('2009-01-03','2025-06-30'); C=pd.read_csv('/tmp/who/cm/f.csv',parse_dates=['time']).set_index('time'); C.index=C.index.tz_localize(None).normalize() if C.index.tz is None else C.index.tz_convert(None).normalize()
S=lambda a,lo,hi,j:pd.Series(z[a][:,lo:hi,j].sum(1),D)
F=pd.DataFrame(dict(W=S('W',0,20,1),Dp=S('D',0,20,1),ci=C.FlowInExNtv.astype(float).reindex(D),co=C.FlowOutExNtv.astype(float).reindex(D)))
for a,b in(('2012','2014'),('2015','2018'),('2019','2021'),('2022','2025')):
    f=F[a:b]; w=f.rolling(7).sum(); n=(f.W-f.Dp),(f.ci*0+f.co-f.ci); w7=lambda s:s.rolling(7).sum()
    q=lambda x,y:round(float(x.corr(y,method='spearman')),2)
    ia=w7(n[0])/(w7(f.W+f.Dp)); ib=w7(n[1])/w7(f.co+f.ci)
    cls={}
    for nm,(lo,hi) in dict(small_1_10=(0,7),mid_10_100=(7,13),big_100_1000=(13,20),over=(20,36)).items():
        k=lambda x:w7(S(x,lo,hi,1)[a:b]); cls[nm]=(round(float(k('W').mean()/7)),round(float(k('D').mean()/7)),q((k('W')-k('D')),w7(n[1])))
    print(a,b,'in',q(f.Dp,f.ci),'out',q(f.W,f.co),'net 7d',q(w7(n[0]),w7(n[1])),'share 7d',q(ia,ib),'size ratio in/out',round(f.Dp.sum()/f.ci.sum(),2),round(f.W.sum()/f.co.sum(),2),cls)
