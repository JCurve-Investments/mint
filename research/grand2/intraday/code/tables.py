from showmap import *
import pandas as pd
R=[]
for lab,a,b in (('design 2020-22','2020-03','2022-12'),('choose 2023','2023-01','2023-12'),('final 2024-25H1','2024-01','2025-06')):
    n,E,G,ym=load(a,b);mu,t=ms(E);g,tg=ms(G)
    for i,k in enumerate(n):
        for w,wn in enumerate(('rank','top10')):
            for d,dn in enumerate((0,1,2,6)):
                for j,h in enumerate(Hs): R.append((lab,k,wn,dn,h*5,round(float(mu[i,w,d,j]),2),round(float(abs(mu[i,w,d,j]/t[i,w,d,j])) if t[i,w,d,j] else 0,2),round(float(abs(mu[i,w,d,j])/2),2),*( [round(float(q),2) for q in g[i,j]] if (w,dn)==(0,1) else [None]*4)))
x=pd.DataFrame(R,columns=['block','signal','weights','delay_bars','hold_min','gross_bp','se','breakeven_bp_per_side','g1_10','g11_30','g31_60','g61_100']);x.to_csv(OUT+'map.csv.gz',index=False)
y=x[(x.weights=='top10')&(x.signal!='')].assign(a=lambda q:q.gross_bp.abs())
fam=y.signal.str.replace(r'[\d|].*','',regex=True).str.replace('REVraw|REVunexpl','REV',regex=True).str.replace('PREMdm','PREM');y['fam']=fam
print(y[y.delay_bars==1].pivot_table(index=['fam'],columns=['block','hold_min'],values='a',aggfunc='max').round(1).to_string())
z=y[(y.signal.isin(['REVraw1','REVraw3','REVraw12','FLOW3','PEER12','LEAD6','TOD20','PREM1','PREM12','PREM96']))&y.hold_min.isin([5,30,480])];print(z.pivot_table(index='signal',columns=['block','hold_min','delay_bars'],values='gross_bp').to_string())
