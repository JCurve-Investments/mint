from ridge import *
import sys
# forward beta-adjusted return by raw premium (8h mean, relative to the cross-section median), bp
B=[-1e9,-40,-20,-10,-5,-2,2,5,10,20,40,1e9]
rows=[]
for m in months('2020-03',sys.argv[1]):
    d=get(m);r=np.nan_to_num(d['ret']).astype(float);rp=np.nan_to_num(d['retp']).astype(float);K,N=r.shape;ok=d['ok']
    p=np.where(ok,d['raw_prem']*1e4,np.nan);p=p-np.nanmedian(p,1,keepdims=True)
    for h in(8,24,72):
        k=np.arange(0,K-h,4)
        for nm,q in(('tot',r),('price',rp)):
            c=np.vstack([np.zeros(N),np.cumsum(q,0)]);y=(c[k+h]-c[k]);y=np.where(ok[k],y,np.nan);y=y-np.nanmean(y,1,keepdims=True)*d['beta'];b=np.digitize(p[k],B)-1;b=np.where(np.isfinite(p[k]),b,-1)
            for g in range(11):
                x=y[b==g]
                if len(x): rows.append((m,h,nm,g,x.sum()*1e4,len(x)))
x=pd.DataFrame(rows,columns=['m','h','nm','g','s','n']);x['y']=x.m.str[:4]
lab=['<-40','-40:-20','-20:-10','-10:-5','-5:-2','mid','2:5','5:10','10:20','20:40','>40']
for y,q in x.groupby('y'):
    for h in(8,24,72):
        for nm in('tot','price'):
            z=q[(q.h==h)&(q.nm==nm)].groupby('g')[['s','n']].sum().reindex(range(11));print(y,h,f'{nm:5s}',' '.join(f'{l}:{a:6.0f}' for l,a in zip(lab,z.s/z.n)))
    print('   share of contract-hours',(z.n/z.n.sum()*100).round(1).tolist())
