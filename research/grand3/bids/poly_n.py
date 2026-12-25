"""Rule N, frozen form, on Polymarket. usage: poly_n.py count | look A | look B (outcomes are joined only by 'look')."""
import sys,json,numpy as np,pandas as pd
import eng
D='/home/user/w/data/r3/bids/poly/';RUN='/home/user/w/run/r3/bids/'
def fills(dist=40.,lag=0.,which='yn'):
    z=np.load(RUN+'poly_use.npz');m=pd.read_parquet(D+'markets2.parquet',columns=['question','slug','event','nday','half','yn','use','created_at']);g,ts,p,n,y=[z[c] for c in('g','ts','p','n','y')]
    k=(p>0)&(p<100)&(n>0)&(m.yn.values[g] if which=='yn' else ~m.yn.values[g]);g,ts,p,n,y=[x[k] for x in(g,ts,p,n,y)];nd=np.where(m.nday.notna(),pd.to_datetime(m.nday).values.astype('datetime64[s]').astype('i8'),-1).astype('f8');O=[]
    for side in((0,) if which=='yn' else (0,1)):
        F,nb=eng.run(g,ts,np.round(p if side==0 else 100-p,4),n,y if side==0 else ~y,nd,18,dist,5,24.,lag,False);f=pd.DataFrame(F,columns=eng.FC);f['side']=side;O.append(f);print(which,'side',side,'contract-hours with a bid',nb)
    f=pd.concat(O,ignore_index=True);i=f.g.astype(int).values
    for c in('question','slug','event','nday','half'): f[c]=m[c].values[i]
    f['t']=pd.to_datetime(f.t0,unit='s');f['s']=np.minimum(100,f.vh/2);return f
def outcome(f):
    m=pd.read_parquet(D+'markets2.parquet',columns=['v','settled']);i=f.g.astype(int).values;v=m.v.values[i];f['v']=np.where(f.side==0,v,1-v);f['settled']=m.settled.values[i];f['pnl']=(1-f.v)*100-f.bid;f['day']=f.nday.dt.date;return f
if __name__=='__main__':
    if sys.argv[1]=='count':
        for w in('yn','team'):
            f=fills(which=w);print(f.groupby(['half',f.t.dt.to_period('Q')]).agg(n=('g','size'),ev=('event','nunique')).unstack(0).to_string());print(f.bid.describe().round(1).to_dict(),'median shares through',f.vh.median())
