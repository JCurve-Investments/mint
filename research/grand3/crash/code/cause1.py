"""Causes from bars and what was known at placement. Net profit per order: coin pairs no hedge; contracts less Bitcoin (as registered). Slopes with day-clustered errors."""
from base import *
import glob
def getE(k):
    r=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(R3+f'evt/{k}_*'))],ignore_index=True).drop(columns=['Ppath']);r['d']=r.ts//86400000;r['k']=k;r['y']=r.m.str[:4]
    c=(np.where(r.g>0,.0025,.001)+.0025) if k in'bc' else (np.where(r.g>0,.002,.0002)+.002);r['cost']=c;r['net']=r.raw-c;r['neth']=r.raw-r.btc-c-.0012;return r
def cl(y,X,g):
    """OLS with cluster errors"""
    X=np.asarray(X,float);y=np.asarray(y,float);A=np.linalg.pinv(X.T@X);b=A@X.T@y;e=y-X@b;S=pd.DataFrame(X*e[:,None]).groupby(np.asarray(g)).sum().values;n=len(S);V=A@(S.T@S)@A*n/(n-1);return b,np.sqrt(np.diag(V))
def mean(y,g): b,s=cl(y,np.ones((len(y),1)),g);return f'{100*b[0]:.2f} ({100*s[0]:.2f})'
if __name__=='__main__':
    R=pd.concat([getE(k) for k in 'bao'],ignore_index=True)
    for k in 'bao':
        r=R[R.k==k];f=r[r.through<-.001]
        print('\n==',k,'touched',len(r),'filled by old rule',len(f),'mean net %',mean(f.net,f.d),'hedged',mean(f.neth,f.d))
        print(' depth through the order: share, net % (se)')
        for lo,hi in((-.001,.0001),(-.0025,-.001),(-.005,-.0025),(-.01,-.005),(-.02,-.01),(-.04,-.02),(-.08,-.04),(-1,-.08)):
            q=r[(r.through>lo)&(r.through<=hi)&(r.g==0)]
            if len(q)>5: print(f'   {-100*hi:.2f} to {-100*lo:.2f}%: {len(q):5d}  net {mean(q.net,q.d)}  after 1 min {mean(q.r1,q.d)} 60 min {mean(q.r60,q.d)}  hedged {mean(q.neth,q.d)}')
        print(' horizon returns from fill price (no cost):',{H:mean(f[f'r{H}'],f.d) for H in(1,5,15,60,240)})
        print(' Bitcoin same horizons:',{H:mean(f[f'b{H}'],f.d) for H in(1,5,15,60,240)})
        # beta to Bitcoin after fill: what remains
        for H in(15,60,240):
            q=f.dropna(subset=[f'r{H}',f'b{H}']);b,s=cl(q[f'r{H}']-q.r1,np.c_[np.ones(len(q)),q[f'b{H}']-q.b1],q.d);print(f'  minute 1 to {H}: alpha {100*b[0]:.2f} ({100*s[0]:.2f}) beta {b[1]:.2f} ({s[1]:.2f})')
        V=['br','dbr','br5','med15','btc15','btc60','btc1440','own15','own5','own60','own1440','dist','vol','vr15','lqv','rank','age','prior60']
        f=f.assign(lqv=np.log10(f.qv24.clip(lower=1)),h=(f.ts//3600000)%24);Q=f.dropna(subset=V).copy();Z=Q[V].rank(pct=True)-.5
        print(' single slopes: change in net % from lowest to highest rank (se) | hedged | top third, bottom third net')
        for v in V: b,s=cl(Q.net,np.c_[np.ones(len(Q)),Z[v]],Q.d);b2,s2=cl(Q.neth,np.c_[np.ones(len(Q)),Z[v]],Q.d);print(f'   {v:8s} {100*b[1]:6.2f} ({100*s[1]:.2f}) | {100*b2[1]:6.2f} ({100*s2[1]:.2f}) | {100*Q.net[Z[v]>1/6].mean():.2f} {100*Q.net[Z[v]<-1/6].mean():.2f}')
        hh=pd.cut(f.h,[-1,5,11,17,23],labels=['0-5','6-11','12-17','18-23']);print(' hour',{a:(len(q),mean(q.net,q.d)) for a,q in f.groupby(hh,observed=True)});print(' year',{a:(len(q),mean(q.net,q.d),mean(q.neth,q.d)) for a,q in f.groupby('y')})
