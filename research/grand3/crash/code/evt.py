"""Every order touched by the minute low (thr=0), registered timing, with what was known at placement. usage: evt.py b|a|o FROM TO"""
from base import *
import warnings;warnings.filterwarnings('ignore')
os.makedirs(R3+'evt',exist_ok=True);os.makedirs(R3+'gate',exist_ok=True)
def ret(c,n): x=np.full(c.shape,np.nan,'f4');x[...,n:]=c[...,n:]/c[...,:-n]-1;return x
def feats(Z,br,bc,S,k):
    """market-wide series; own series are computed per coin"""
    C=Z[:,:,3];r15=ret(C,15);return dict(med15=np.nanmedian(r15,0),br5=np.nansum(r15<-.05,0)/np.maximum(np.isfinite(r15).sum(0),1),btc15=ret(bc,15),btc60=ret(bc,60),btc1440=ret(bc,1440),br=br,dbr=br-np.r_[np.full(5,np.nan),br[:-5]]),r15
def one(k,m,depth=.08):
    S,Z,t0,a,b=loadk(k,m);h=m>='2020-02'
    if h: C,bo,bc=old(m)
    if not h: j=S.index('BTCUSDT');bo,bc=ff(Z[j,:,0]),ff(Z[j,:,3])
    br=breadth(C if k=='a' else Z[:,:,3]);prev=os.path.exists(DD+f'{k}_{pm(m,-1)}.npy') if k in 'ab' else os.path.exists(OLD+pm(m,-1)+'.npy')
    a+=1440*(not prev)
    np.savez(R3+f'gate/{k}_{m}.npz',br=br[a:b].astype('f4'),t0=t0+a*60000,bc=bc[a:b])
    if np.nanmax(br[a:b])<.25: return None
    M,r15=feats(Z,br,bc,S,k);age=np.zeros(len(br),int);g=br>=.25
    for t in range(1,len(g)): age[t]=age[t-1]+1 if g[t] else 0
    X=[]
    for i,s in enumerate(S):
        z=Z[i]
        if np.isfinite(z[:,3]).sum()<30: continue
        P,ref,fr=order(z,br,1,depth=depth);o_,h_,l,c=z[:,:4].astype('f8').T;R=run(o_,h_,l,c,P,ref,fr,a,b,240,True,0.)
        if not R: continue
        r=pd.DataFrame(np.array(R,'f8'),columns=['t','e','g','x','px','worst']).astype({'t':int,'x':int});t=r.t.values;q=t-2;cf=ff(c);v=z[:,4].astype('f8');cv=np.r_[0,np.nancumsum(v)];lr=np.r_[0,np.diff(np.log(cf))];s2=np.r_[0,np.cumsum(lr**2)];n=len(c)
        r['sym']=s;r['i']=i;r['rank']=i+1;r['ts']=t0+t*60000;r['tx']=t0+r.x*60000;r['raw']=r.px/r.e-1;r['ref']=ref[t];r['P']=P[t];r['through']=l[t]/P[t]-1;r['mark']=c[t]/r.e-1;r['qv']=v[t]
        tt=np.minimum(t+1,n-1);r['btc']=bo[r.x.values]/bo[tt]-1;r['lowpath']=[np.nanmin(l[u:w+1])/e-1 for u,w,e in zip(t,r.x.values,r.e.values)]
        for H in(1,5,15,60,240): r[f'r{H}']=cf[np.minimum(t+H,n-1)]/r.e-1;r[f'b{H}']=bc[np.minimum(t+H,n-1)]/bc[t]-1
        r['own15']=r15[i,q];r['own5']=cf[q]/cf[np.maximum(q-5,0)]-1;r['own60']=cf[q]/cf[np.maximum(q-60,0)]-1;r['own1440']=cf[q]/cf[np.maximum(q-1440,0)]-1;r['dist']=P[t]/cf[q]-1
        r['vol']=np.sqrt((s2[q-15]-s2[np.maximum(q-1440,0)])/1425);r['qv24']=cv[q+1]-cv[np.maximum(q-1439,0)];r['vr15']=(cv[q+1]-cv[q-14])/np.maximum(r.qv24/96,1)
        for n_,x in M.items(): r[n_]=x[q]
        r['age']=age[q];r['Ppath']=[P[u:min(u+31,n)].tolist()+[np.nan]*max(0,31-(n-u)) for u in t];X.append(r)
    if not X: return None
    r=pd.concat(X,ignore_index=True);r['nset']=len(S);r['m']=m;r['same_min']=r.groupby('ts').ts.transform('size');ts=np.sort(r.ts.values);r['prior60']=np.searchsorted(ts,r.ts.values-60000)-np.searchsorted(ts,r.ts.values-61*60000);return r
if __name__=='__main__':
    k,FR,TO=sys.argv[1:4]
    for m in months(k):
        if not FR<=m<=TO or not has(k,m) or os.path.exists(R3+f'gate/{k}_{m}.npz') : continue
        r=one(k,m)
        if r is not None: r.to_parquet(R3+f'evt/{k}_{m}.parquet')
        print(k,m,0 if r is None else (len(r),int((r.through<-.001).sum())),time.strftime('%X'),flush=True)
