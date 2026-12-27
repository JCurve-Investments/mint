"""Set e: forms on Coinbase bars, 60 days ranked 41 to 100 by gate minutes. Gate and 24-hour screen from Binance pairs, prices, ranks and fills from Coinbase."""
from port import *
import evt2,capital
from strict import book
import warnings;warnings.filterwarnings('ignore')
import glob;D=sorted(set(os.path.basename(f)[:10] for q in (D3,DD) for f in glob.glob(q+'cb/*.parquet')));X={.08:[],.12:[],.16:[]}
for d in D:
    f=[q+f'cb/{d}.parquet' for q in (D3,DD) if os.path.exists(q+f'cb/{d}.parquet')][0]
    if not os.path.exists(f): print('missing',d);continue
    m=d[:7];q=pd.read_parquet(f);S,Z,t0,a,b=evt2.load3('b',m);br,bc=evt2.gate_full('b',m,t0,Z.shape[1]);lo=int((pd.Timestamp(d).value//10**6-t0)//60000);C=[];sy=[]
    for s,y in q.groupby('sym'):
        i=S.index(s);z=np.full((Z.shape[1],6),np.nan);kk=((y.ts*1000-t0)//60000).astype(int).values;ok=(kk>=0)&(kk<len(z));z[kk[ok]]=np.c_[y.o,y.h,y.l,y.c,y.v*y.c,y.v>0][ok];z[:,3]=pd.Series(z[:,3]).ffill(limit=30).values;C.append((s,i,z));sy.append(s)
    for dep in X:
        P0=[];
        for s,i,z in C:
            P,ref,fr=order(z,br,1,depth=dep,dead=-9.);cf=ff(Z[i,:,3]);tt=np.arange(len(cf));k=np.maximum(tt-2,0);bad=cf[k]/cf[np.maximum(k-1440,0)]-1<-.4;P0.append((np.where(bad,np.nan,P),ref,fr))
        N=np.full((len(C),Z.shape[1]),np.nan)
        for j,(s,i,z) in enumerate(C):
            cf=ff(z[:,3]);lr=np.r_[0,np.diff(np.log(cf))];qv=capital.shift(cf,2);s60=np.sqrt(capital.shift(capital.roll(lr**2,60),2))+1e-5;N[j]=(P0[j][0]/qv-1)/s60
        for j,(s,i,z) in enumerate(C):
            o,h,l,c=z[:,:4].T.astype('f8');P,ref,fr=P0[j];R=evt2.run2(o.copy(),h.copy(),l.copy(),c.copy(),P,ref,fr,lo,min(lo+1440,b),240,.001)
            cf=ff(c);of=np.where(np.isfinite(o),o,np.r_[cf[0],cf[:-1]])
            for t,e,g,x,px in R:
                t=int(t);ix=np.minimum(t+np.arange(242),len(cf)-1);X[dep].append(dict(d=d,sym=s,ts=t0+t*60000,e=e,g=g,ref=ref[t],raw=px/e-1,nears=int((N[:,t]>=N[j,t]).sum()),live=int(np.isfinite(N[:,t]).sum()),cp=cf[ix]/e-1,op=of[ix]/e-1,coins=len(C),usd=z[t,4]))
O={};H=[]
print('days',len(D),'touched',{k:len(v) for k,v in X.items()});R={k:pd.DataFrame(v).sort_values('ts',kind='stable').reset_index(drop=True) for k,v in X.items()}
F={'base':[(.08,.5,None,.10)],'A':[(.08,.5,.005,.10)],'B':[(.12,.5,.01,.10)],'C':[(.08,1.,.005,.05),(.16,1.,.005,.05)]};IX2=pd.Index(D);W={}
for f,legs in F.items():
    tot=pd.Series(0.,index=IX2);tot2=tot.copy();n=0;Y=[];tm=0
    for dep,fr,w,cap in legs:
        r=R[dep];cp=np.stack(r.cp);op=np.stack(r.op);J,px=exit_rule(cp,op,None,(r.ref/r.e-1).values,frac=fr);px=np.asarray(px);c=np.where(r.g>0,.0025,.001)+.0025;c2=np.where(r.g>0,.0075,.004)+.0075
        if w is None:
            z=np.zeros(len(r),bool);ww=np.zeros(len(r))
            for co,g in r.groupby('coins'): i=g.index.values;z[i]=book(g,g.ts.values+J[i]*60000,.10/co,key='nears');ww[i]=.10/co
        else: z=book(r,r.ts.values+J*60000,w,cap=cap,key='nears');ww=np.full(len(r),w)
        tot+=(ww*(px-c)*z).__class__ and pd.Series(ww*(px-c)*z).groupby(r.d.values).sum().reindex(IX2,fill_value=0);tot2+=pd.Series(ww*(px-c2)*z).groupby(r.d.values).sum().reindex(IX2,fill_value=0);n+=int(z.sum());Y+=list((px-c)[z])
    W[f]=tot;t=tot.mean()/tot.std()*len(tot)**.5;x=tot-W['base'];tx=x.mean()/x.std()*len(x)**.5 if f!='base' else 0;O[f]=dict(fills=n,net=100*np.mean(Y),sum=100*tot.sum(),t=t,small_fee=100*tot2.sum(),over_base=100*x.sum(),t_over=tx,days_pos=float((tot>0).sum()),days=int((tot!=0).sum()),worst=100*tot.min());print(f"{f:5s} fills {n} net {100*np.mean(Y):.2f}% | sum over 60 days {100*tot.sum():.2f}% of account (t {t:.1f}); fees .40/.60: {100*tot2.sum():.2f} | over base {100*x.sum():.2f} (t {tx:.1f}) | days up {(tot>0).sum()} of {(tot!=0).sum()} worst {100*tot.min():.2f}")

print({f:{y:round(100*W[f][[d[:4]==y for d in W[f].index]].sum(),2) for y in map(str,range(2018,2026))} for f in W})
z=W['C'];z=z[z!=0];print('C fill days',len(z),'since 2022 per year on these days',100*z[[d>='2022' for d in z.index]].sum()/3.5,'fill days since 2022',sum(d>='2022' for d in z.index))
