"""Which signals known at the hour tell a runaway from news. usage: split.py D"""
from eng import *
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
f=pd.read_parquet(S+f'f_{sys.argv[1]}.parquet')
f=f[~f['cat'].isin(['Financials'])] if len(sys.argv)>2 else f
f['hod']=(f.h//HR%24)//4*4; f['quiet']=(f.h-f.tl)/60e6; f['gapa']=f.gap; f['beyondL']=f['last']-f.bid
f['nx']=f.nx.fillna(100*f.won); f['mtm']=f.nx-f.bid
Q=dict(cat=None,F=[0,10,20,35,50,65,80,90,100],bid=[0,2,5,10,20,35,50,65,80,100],hrs=[0,1,3,6,12,24,72,240,1e6],nsw=[0,1,4,10,30,100,1000,1e7],vol=[0,20,100,500,2000,10000,1e5,1e9],age=[0,1,3,6,24,96,1e6],quiet=[0,2,10,60,240,1440,1e6],gap=[-100,-5,0,3,6,10,20,100],hod=None,beyondL=[-100,0,5,10,20,30,50,100],size=[0,1,5,20,100,1000,1e7],prints=[0,1,2,4,10,1000],Y=None)
for k,b in Q.items():
    if b: f['_']=pd.cut(f[k],b)
    else: f['_']=f[k]
    R=[]
    for p,v in f.groupby('per'):
        r=table(v,'_',cols=('g','mtm'),minn=40)
        if len(r): R.append(r.set_index('_')[['n','won','g','g_se','g_w','g_wse','mtm','usd']].add_suffix(p))
    print('\n##',k);print(pd.concat(R,axis=1).sort_index().round(1).to_string())
