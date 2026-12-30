"""python3 -B runw.py <asset> <bank no> <histories> <part> <parts>: every specialist in every recipe -> /tmp/in/w_<asset>_<bank>_<part>.npz (daily returns, features known at the start of the day)"""
import sys; from spec import *; import worlds as Wd, real, cond
def feats(W,w,R):
    a=W['asset']; k=PPD[a]; q=W['p'][::k]; T=len(q)-1; f=1. if a=='btc' else 252/365; r=lambda n:max(2,int(round(n*f))); v=np.fmax(np.nan_to_num(evol(q),nan=.03),1e-5); s=pd.Series
    F=[mv(q,v,r(L)) for L in(5,20,40,90,200,365)]; vm=s(v).rolling(r(365),min_periods=40).median().bfill().values; F+=[np.log(v/vm),np.log(v/np.r_[np.full(r(30),v[0]),v[:-r(30)]])]
    c=np.abs(np.diff(q,prepend=q[0])); F.append(np.r_[np.zeros(r(40)),np.abs(q[r(40):]-q[:-r(40)])/np.maximum(s(c).rolling(r(40)).sum().values[r(40):],1e-9)])
    x=np.r_[0.,np.diff(np.log(q))]; s5=s(x).rolling(5).sum(); F.append(np.nan_to_num((s5.rolling(r(120)).var()/(5*s(x).rolling(r(120)).var())).values,nan=1.)); z=s(x/np.r_[v[0],v[:-1]]); F.append(np.log(z.rolling(r(60),min_periods=5).apply(lambda u:np.abs(u).max(),raw=True).fillna(2).clip(.3,20).values))
    F.append(np.log(q/s(q).rolling(r(365),min_periods=1).max().values)/(v*60**.5)); m=s(q).rolling(20); F.append(np.nan_to_num(((q-m.mean())/m.std()).values)); F.append(np.r_[W['fund'][0],W['fund']])  # yesterday's funding (repair after the review: it was the same day's)
    F.append(np.r_[W['ir'],W['ir'][-1]])
    n0=len(F)
    for nm in SP(a): e=np.r_[0.,np.cumsum(np.log1p(np.clip(R[nm],-.9,None)))]; d=np.zeros(T+1); L=r(60); d[L:]=e[L:]-e[:-L]; F.append(d)
    return np.array(F,np.float32).T[:T]
FN=['t5','t20','t40','t90','t200','t365','vol','volchg','er40','vr','jump','dd','band','fund','rate']
def SP(a): return [n for n in NAMES if a=='btc' or n!='funding']
def pack(W):
    R,w,V=allspecs(W); a=W['asset']; k=PPD[a]; X=feats(W,w,R); S0=W['S0']; Y=np.array([R[n][S0:] for n in SP(a)],np.float32).T; q=W['p'][::k]
    return Y,X[S0:],np.array([w[n][::k][S0:] if n in w else 0*Y[:,0] for n in SP(a)],np.float32).T,q[S0:]
if __name__=='__main__':
    a,b,n,p,ps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); R=Wd.recipes(a,extra=220); J=[(i,h) for h in range(n) for i in range(len(R))][p::ps]; Y=[];X=[];H=[];Q=[];M=[]
    for i,h in J: W=Wd.make(a,R[i],h,b); y,x,ws,q=pack(W); Y.append(y);X.append(x);Q.append(q.astype(np.float32));H.append(W['phase'][W['S0']:].astype(np.int8)); M.append((i,h))
    np.savez(f'/tmp/in/w_{a}_{b}_{p}.npz',Y=np.array(Y),X=np.array(X),H=np.array(H),Q=np.array(Q),M=np.array(M))
