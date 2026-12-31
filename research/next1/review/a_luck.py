import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/next1/review')
from a_rule import *
import numba
W=numba.njit
def pair(p,ir,days,name,acc,l=.001*PB,on=None):
    w,v=spec.weights(dict(asset='btc',p=p)); n=len(p)//4; w=w['E1'][:4*n]; r0=go(w=w,p=p,v=v,ir=ir,gold=0)[0]; o=[]
    for md in(0,1,2): r=go(w=w,p=p,v=v,ir=ir,gold=0,acc=acc,mn=l,lot=l,mode=md)[0]; o.append(cagr(r[on])-cagr(r0[on]))
    return o
rng=np.random.default_rng(11); s0=int(np.argmax(W1))
print('--- start hours (Bitcoin half with T-bills, .001 step, since Oct 2015): R / rest stays due / lost, against ideal')
for acc in(5e3,1e4):
    Z=[]
    for h in range(24):
        q=M.p[h::6].astype(float); n=(len(q)-1)//4; Z.append(pair(q[:4*n+1],M.ir[:n],None,h,acc,on=np.arange(s0,n)))
    Z=np.array(Z); print(acc,'mean',Z.mean(0).round(2),'lowest',Z.min(0).round(2),'highest',Z.max(0).round(2),'R better than rest-due in',(Z[:,0]>Z[:,1]).sum(),'of 24; 6 random hours',sorted(rng.choice(24,6,replace=False)))
A=pd.read_parquet('/tmp/bk/um/h.parquet'); A['s']=A.s.astype(str); g=A.groupby('s').t.agg(['min','max','count']); ok=g[(g['min']<'2021-06-01')&(g['max']>='2025-06-29')&(g['count']>.995*((g['max']-g['min'])/pd.Timedelta('1h')))].index.difference(['BTCUSDT','BTCDOMUSDT','DEFIUSDT','ETHUSDT']); pick=sorted(rng.choice(ok,10,replace=False)); print(len(ok),'coins fit; drawn:',pick)
irs=pd.Series(M.ir,RD[:ND] if len(RD)>=ND else RD)
for acc in(5e3,1e4):
    for l,nm in((.001*PB,'step $107'),(100,'min $100, no step')):
        Z=[]
        for k in pick:
            c=A[A.s==k].drop_duplicates('t').set_index('t').c; c=c.reindex(pd.date_range(c.index[0].ceil('D'),'2025-06-26',freq='6h')).ffill(); q=c.values.astype(float); n=(len(q)-1)//4; ir=irs.reindex(c.index[:4*n:4]).fillna(0).values
            if nm[0]=='s': Z.append(pair(q[:4*n+1],ir,None,k,acc,l,np.arange(250,n)))
            else:
                w,v=spec.weights(dict(asset='btc',p=q[:4*n+1])); w=w['E1']; r0=go(w=w,p=q,v=v,ir=ir,gold=0)[0]; Z.append([cagr(go(w=w,p=q,v=v,ir=ir,gold=0,acc=acc,mn=l,mode=m)[0][250:])-cagr(r0[250:]) for m in(0,1,2)])
        Z=np.array(Z); d=Z[:,0]-Z[:,1]; print(acc,nm,'mean',Z.mean(0).round(2),'error',(Z.std(0,ddof=1)/10**.5).round(2),'R less rest-due %.2f (%.2f), better in %d of 10'%(d.mean(),d.std(ddof=1)/10**.5,(d>0).sum()),'worst R',Z[:,0].min().round(2))
# real whole lots and real dollars, the account grows: restart every quarter-year for one year, start price set to p0
@W
def lots(p,w,v,ir,acc,p0,U,mnd,ro,mode,ideal):
    nd=len(ir); k=p0/p[0]; E=acc; b=0.; due=False; prev=0.; z=0.; zt=0; hi=acc; mf=0.; off=0.
    for d in range(nd):
        for h in range(4):
            i=4*d+h; P=p[i]*k; want=.5*w[i]*E; df=want-b*P
            if w[i]!=prev or (h==0 and abs(df)>.02*E): due=True
            prev=w[i]
            if due:
                q=abs(df)/P if ideal else np.floor(abs(df)/P/U+.5+1e-9)*U
                if df<0: q=min(q,b)
                if w[i]==0: q=b
                if q>0 and (ideal or q*P>=mnd or (ro and df<0)): E-=q*P*(.0008+.02*v[i]); b+=q if df>0 else -q; due=False
                elif mode==2 or q==0: due=False if mode==2 else due
            if w[i]==0 and b>1e-12: z=max(z,b*P/E); zt+=1
            E+=b*P*(p[i+1]/p[i]-1)+(E-b*P)*ir[d]/4; hi=max(hi,E); mf=max(mf,1-E/hi)
    return E/acc-1,z,zt/(4*nd),mf
print('--- whole lots of .001 Bitcoin and $100 smallest order, real dollars, one-year runs restarted every 30 days since Oct 2015: mean difference, error (years), worst fall change, Bitcoin left when E1 wants none')
for p0 in(107320.,60000.,30000.):
    for acc in(5e3,1e4):
        for ro,md,t in((False,0,'R, minimum also on exits'),(True,0,'R, sells reduce-only')):
            o=[]
            for s in range(s0,ND-365,30):
                a=(P[4*s:4*(s+365)+1].astype(float),I.wb[4*s:4*(s+365)],I.vb[4*s:4*(s+365)],M.ir[s:s+365]); x=lots(*a,acc,p0,.001,100.,ro,md,False); y=lots(*a,acc,p0,.001,100.,ro,md,True); o.append([100*(x[0]-y[0]),100*(x[3]-y[3]),100*x[1],100*x[2]])
            o=np.array(o); print(p0,acc,t,'%.2f (%.2f), range %.1f to %.1f; fall %+.2f (most %+.2f); left at zero: most %.2f%% of account, %.1f%% of time'%(o[:,0].mean(),o[:,0].std()/9.7**.5,o[:,0].min(),o[:,0].max(),o[:,1].mean(),o[:,1].max(),o[:,2].max(),o[:,3].mean()))
