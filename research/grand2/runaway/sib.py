"""(1) Do sibling brackets tell a runaway from news? (2) Who earns what takers lose: maker profit by distance of the trade from the fair price."""
from pick2 import line,YR
from eng import *
def sibs(b,x,per):
    A=x.A; ev=x.C.event.values; idx={}; 
    for i,e in enumerate(ev): idx.setdefault(e,[]).append(i)
    r=[]
    for i,h,t in zip(b.i.astype(int),b.h,b.t):
        mv=0;mvt=0;k=0
        for j in idx[ev[i]]:
            if j==i: continue
            a,z=A['st'][j],A['st'][j+1]; ts=A['ts'][a:z]; p=np.searchsorted(ts,h); q=np.searchsorted(ts,t-1_000_000); u=np.searchsorted(ts,t+60_000_000)
            if p==0 or ts[p-1]<h-24*HR: continue
            k+=1; f=np.median(A['py'][a+max(0,p-5):a+p])
            if q>p and np.abs(A['py'][a+q-1]-f)>=10: mv+=1
            if u>q and np.abs(A['py'][a+u-1]-f)>=10: mvt+=1
        r.append((k,mv,mvt))
    return np.array(r)
if __name__=="__main__":
    b=pd.read_parquet(S+'base.parquet'); X=[Data('design'),Data('late')]
    late=b.per.values!='A'; D0=pd.read_parquet(S+'con_design.parquet'); isd=np.zeros(len(b),bool)
    # rows come first from the design block, then from the late block
    cut=np.flatnonzero(np.diff(b.index.values)<0); names=X[0].C.ticker.values; ok=b.i.astype(int).values; isd=(ok<len(names)); isd=isd&(np.where(isd,names[np.minimum(ok,len(names)-1)],'')==b.ticker.astype(str).values)
    r=np.zeros((len(b),3)); r[isd]=sibs(b[isd],X[0],0); r[~isd]=sibs(b[~isd],X[1],1); b['k'],b['mv'],b['mvt']=r.T
    b['sib']=np.where(b.k==0,'no sibling price',np.where(b.mv>0,'sibling moved before the fill','siblings still before')); b['sib2']=np.where(b.k==0,'no sibling price',np.where(b.mvt>0,'sibling moves within the minute','siblings still in the minute')); b['burst']=np.where(b['last']-b.bid>=30,'one order, 30+ from the last price','price had already come near')
    b['many']=pd.cut(b.prints,[0,1,3,10,1000]).astype(str); b['px']=pd.cut(b.F,[40,50,60,70,80,90,100]).astype(str); b['thru']=pd.cut(b.bid-b.best,[0,2,5,10,20,100]).astype(str)
    pd.set_option('display.width',250)
    O=[]
    for by in('sib','sib2','burst','many','px','thru'): q=table(b,['per',by],cols=('g',),minn=20).rename(columns={by:'group'}); q.insert(0,'split',by); O.append(q)
    O=pd.concat(O); O.to_csv(H+'/out/signals.csv',index=False,float_format='%.2f'); print(O.round(1).to_string(index=False))
    # (2)
    R=[]
    for w,x in zip(('design','late'),X):
        A=x.A; med=np.full(len(A['ts']),np.nan); k=np.arange(len(x.sa)); s0=x.sst[x.sc]; P=A['py'][x.sb]
        M=np.full((5,len(k)),np.nan)
        for q in range(5):
            j=k-1-q; o=j>=s0; M[q,o]=P[j[o]]
        import warnings; warnings.simplefilter('ignore'); f=np.nanmedian(M,axis=0); f[k-s0<3]=np.nan
        ln=x.sb-x.sa+1; fair=np.repeat(f,ln); con=np.repeat(x.sc,ln); s=np.where(A['side'],1,-1); paid=np.where(A['side'],A['py'],100-A['py']); dist=(A['py']-fair)*s; won=np.where(A['res'][con]==A['side'],100,0); mk=paid-won
        t=pd.DataFrame(dict(dist=dist,mk=mk,n=A['n'],ev=x.C.event.values[con],paid=paid,cat=x.C['cat'].values[con])); t=t[(t.paid>=36)&(t['cat']!='Financials')&t.dist.notna()]; t['d']=pd.cut(t.dist,[-100,-10,-3,3,10,20,30,50,100])
        for c,z in t.groupby('d',observed=True): m,e,_=cl(z.mk,z.n,z.ev); m1,e1,_=cl(z.mk,np.ones(len(z)),z.ev); R.append(dict(block=w,dist=str(c),trades=len(z),share=100*len(z)/len(t),maker_c=m1,se=e1,by_size=m,se_size=e,share_of_gain=100*z.mk.sum()/t.mk.sum()))
    R=pd.DataFrame(R); print(R.round(1).to_string(index=False)); R.to_csv(H+'/out/who_earns.csv',index=False,float_format='%.2f')
