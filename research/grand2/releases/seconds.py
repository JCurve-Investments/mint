"""Where inside the first minute the move happens; trades 1 to 30 seconds after release; oracle ceilings."""
from design import *
O={}
def load(c,m):
    X=[]
    for t in m.t:
        f=P+f'sec/{c}-{t:%Y-%m-%d}.npz'
        g=np.full(1500,np.nan)
        if os.path.exists(f):
            x=np.load(f)['x']
            if len(x): i=(x[:,0]+600).astype(int); g[i]=x[:,1]; cl=np.full(1500,np.nan); cl[i]=x[:,4]; cl=pd.Series(cl).ffill().values; g=np.where(np.isnan(g),np.r_[np.nan,cl[:-1]],g)
        X.append(g)
    return np.array(X)          # price at the start of second k = column 600+k
if __name__=='__main__':
    K=(0,1,2,3,5,10,20,30,60,120,300)
    for c in ('BTC','PAXG'):
        for f in ('CPI','NFP'):
            _,m=rows(c,f); X=load(c,m); L=np.log(X)*1e4
            for lab,q in (('2020-22',(m.t>='2020')&(m.t<SPLIT)),('2023-25',m.t>=SPLIT)):
                q=q.values&np.isfinite(L[:,600-5]); s=m.s.values[q]; l=L[q]; tt=m.t[q]; v={k:[float(z) for z in slope(s,l[:,600+k]-l[:,595],tt)] for k in K}; O[f'{c}_{f}_{lab}_slope']=v
                print(c,f,lab,int(q.sum()),' '.join(f'{k}s:{x[0]:.0f}({x[1]:.0f})' for k,x in v.items()), 'mean |move| 1s,5s,60s',[round(float(np.nanmean(np.abs(l[:,600+k]-l[:,595]))),0) for k in (1,5,60)])
                for d in (-60,1,2,3,5,10,20,30):
                    k=s!=0; xx=(-np.sign(s)*(l[:,900]-l[:,600+d]))[k]; x60=(-np.sign(s)*(l[:,660]-l[:,600+d]))[k]
                    rg=np.array([1e4*(np.nanmax(a)/np.nanmin(a)-1) for a in np.exp(l[k][:,600+max(d,0):602+max(d,0)]/1e4)]) if d>0 else np.zeros(k.sum())
                    co=fee(c)+2*(5 if c=='PAXG' else 1)+.5*rg; a=cl(xx,tt[k]); n=cl(xx-co,tt[k]); O[f'{c}_{f}_{lab}_trade_{d}s']=[*map(float,a),*map(float,n[:2])]; print('   enter',d,'s out 5 min: gross %.0f (%.0f) net %.0f (%.0f) n %d'%(a[0],a[1],n[0],n[1],a[2]))
                k=np.abs(l[:,900]-l[:,540]); O[f'{c}_{f}_{lab}_perfect_direction']=float(np.nanmean(k)); print('   perfect direction -60s to +300s',round(float(np.nanmean(k)),0))
    json.dump(O,open('out/seconds.json','w'),indent=0)
