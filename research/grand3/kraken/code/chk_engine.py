"""Check of the engine on spent Binance data (pairs 101 to 250): same months as the reviewer's own rebuild."""
import numpy as np,pandas as pd
from eng import *
o=pd.read_parquet(W+'fills_c.parquet');o=o[o.form.isin(['C','base1'])]
for m in ['2021-05','2022-06','2024-04','2025-02']:
    S=np.load(BB+f'c_{m}.npz')['syms'].tolist();Z,b0,src=bin_month(m,S);r=pd.DataFrame(run(Bars(Z,b0),gate_month(m),downscreen(Z),{'C':FORMS['C'],'base1':FORMS['R1']}));r['t']=r.m+b0;r['sym']=[S[i] for i in r.i]
    r['net']=r.px/r.e-1-np.where(r.taker,.005,.0035);z=o[o.m==m]
    for f in ('C','base1'):
        a=r[r.form==f];b=z[z.form==f];k=a.merge(b,on=['sym','t','leg'],suffixes=('','_o'));print(m,f,'mine',len(a),round(100*(a.w*a.net).sum(),3),'reviewer',len(b),round(100*(b.w*b.net).sum(),3),'common',len(k),'same price',int((abs(k.e/k.e_o-1)<1e-5).sum()),'same exit',int((abs(k.px/k.px_o-1)<1e-5).sum()))
