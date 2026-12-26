"""python3 -B fc2.py money | cont.   money: MINT's Bitcoin half with four decision hours, other swing readings, real and made-up worlds. cont: trend continuation."""
import sys,json; sys.dont_write_bytecode=True
from fc import *
def tranches(p,H,L,start_day,readers,noise=None):
    """p hourly marks (len 24n+1), H,L hourly; four daily books at 0,6,12,18 h; returns daily gains per reading (mean of four, midnight to midnight), half weight = MINT points"""
    n=(len(p)-1)//24; lp=np.log(p); hr=np.diff(lp)**2; hh,ll=np.log(H),np.log(L); G={k:np.zeros(24*n) for k in readers}; ret=p[1:]/p[:-1]-1
    for h in(0,6,12,18):
        q=p[h::24][:n]; r2=np.r_[np.nan,np.diff(lp[h::24][:n])**2]; dv=np.full(n,np.nan); pk=dv.copy(); m=n-1
        dv[1:]=hr[h:h+24*m].reshape(m,24).sum(1); pk[1:]=(hh[h:h+24*m].reshape(m,24).max(1)-ll[h:h+24*m].reshape(m,24).min(1))**2/(4*math.log(2))
        V=readings(q,pk,dv); on=np.zeros(n,bool); on[30:]=q[30:]>q[:-30]
        for k in readers:
            if k=='true swing of the next 5 days': s=pd.Series(dv).rolling(5).mean().shift(-5).values; v=np.sqrt(s*level(r2,dv)); v=np.where(np.isfinite(v),v,V['today'])
            elif k.startswith('noise'): v=V['today']*noise[int(k[5:])][:n]
            else: v=V[k]
            x,W=book(q,on,v,.4,365.,.0008,31,1); w=np.repeat(W,24)[:24*n-h]; g=np.zeros(24*n); g[h:]=w*ret[h:24*n]; c=np.abs(np.diff(W,prepend=0))*(.0008+.02*np.nan_to_num(v)); g[h+24*np.arange(n)]-=c; G[k]+=g/8
    return {k:v.reshape(n,24).sum(1)[start_day:] for k,v in G.items()}
RD_=['today','hourly moves','high-low range','mean of both','true swing of the next 5 days']
def ev(a,b): return 100*365*(a.mean()/a.std()-b.mean()/b.std())*b.std()
if __name__=='__main__' and sys.argv[1]=='money':
    o={}; c,hi,lo=ohlc(); p=np.r_[c.values[0],c.values]; H=np.maximum(np.fmax(hi.values,p[1:]),p[:-1]); L=np.minimum(np.fmin(lo.values,p[1:]),p[:-1]); n=len(c)//24; rng=np.random.default_rng(3)
    N=[np.exp(.115*pd.Series(rng.standard_normal(n+200)).ewm(halflife=10).mean().pipe(lambda s:(s/s[200:].std())).values[200:]) for _ in range(40)]; day0=c.index[0]
    for nm,a in(('since 2020',int((pd.Timestamp('2020-01-01')-day0).days)),('since October 2015',72)):
        R=tranches(p,H,L,a,RD_+[f'noise{i}' for i in range(40)],N); z=np.array([ev(R[f'noise{i}'],R['today']) for i in range(40)]); o[nm]={k:even(R[k],R['today'],365) for k in RD_[1:]}|dict(meaningless_noise_of_like_size=dict(mean=z.mean(),spread=z.std(),highest=z.max()),link_of_noise=.965,today_points=100*365*R['today'].mean())
        # skill at the same decision: error of the 1-day and 5-day swing forecast (log), midnight book
    print(json.dumps(o,indent=1,default=float))
    sys.path.insert(0,'/home/user/mint/research/engineer/lab'); import gen as GG; W={}
    for w in('neutral','sober','highvol','sideways'):
        D={k:[] for k in RD_[1:]}
        for g in(1,2):
            for h in range(40):
                q,x=GG.make(w,g,h,8101); M_=GG.finish(q,x); R=tranches(M_.p,M_.H,M_.L,GG.S0,RD_); [D[k].append(ev(R[k],R['today'])) for k in D]
        W[w]={k:[round(np.mean(v),2),round(np.std(v)/len(v)**.5,2)] for k,v in D.items()}|dict(second_generator={k:round(np.mean(v[40:]),2) for k,v in D.items()}); print(w,W[w],flush=True)
    o['made-up worlds, 40 histories of 3 years x 2 generators']=W; dump('swing_money',o)
def logit(X,y,w,l2=5.):
    b=np.zeros(X.shape[1]); P=np.eye(X.shape[1])*l2; P[0,0]=.01
    for _ in range(25): m=1/(1+np.exp(-X@b)); g=X.T@(w*(y-m))-P@b; H=(X*(w*m*(1-m))[:,None]).T@X+P; b+=np.linalg.solve(H,g)
    return b
def cases(p,name):
    n=len(p); days=list(range(n)); on,s=C.trend('btc',days,p); v=C.volatility(p); md=C.median_before(v,500); ag=C.age(on); R=[]
    for k,x in enumerate(FC.trades('btc',days,p)):
        if not x['end'] or x['seen']<130: continue
        t=np.arange(x['seen'],x['end']-1)
        if len(t)==0: continue
        R.append(np.c_[t,np.full(len(t),x['end']),p[x['end']]/p[t+1]-1,np.log(ag[t]),np.clip(s[t],0,4),np.log(v[t]/np.where(np.isfinite(md[t]),md[t],v[t])),np.full(len(t),k),np.full(len(t),1/len(t))])
    return np.concatenate(R),on,v
if __name__=='__main__' and sys.argv[1]=='cont':
    import aw                                                            # fast median (same numbers, checked there)
    d,p=M.load(BF,GF)['btc']; q=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); q=q[q.index<END]; mk={'BTC':(np.datetime64(d[0],'D'),p)}|{c:(np.datetime64(q[c].dropna().index[0],'D'),q[c].dropna().values.astype(float)) for c in q.columns}; A=[]; meta={}
    for i,(k,(d0,z)) in enumerate(mk.items()): Rr,on,v=cases(z,k); off=int((d0-np.datetime64('2015-07-21')).astype(int)); Rr=np.c_[Rr,np.full(len(Rr),i),np.full(len(Rr),off)]; A.append(Rr); meta[k]=(off,z,on,v)
    A=np.concatenate(A); day=A[:,0]+A[:,9]; end=A[:,1]+A[:,9]; y=(A[:,2]>0).astype(float); X=np.c_[np.ones(len(A)),(A[:,3]-2.5)/1.2,A[:,4]-1,A[:,5]/.35]; pr=np.full(len(A),np.nan); ba=pr.copy(); coef={}; bt=A[:,8]==0
    D=lambda s:(np.datetime64(s)-np.datetime64('2015-07-21')).astype(int)
    for grp,mask in(('Bitcoin, own past only',bt),('ten coins, learned on all with Bitcoin',~bt)):
        for yr in range(2018 if grp[0]=='B' else 2021,2026):
            for hf in('01','07'):
                a=D(f'{yr}-{hf}-01'); tr=(end<=a)&(bt if grp[0]=='B' else True); te=mask&(day>=a)&(day<a+184)
                if te.sum()==0 or tr.sum()<100: continue
                b=logit(X[tr],y[tr],A[tr,7]); pr[te]=1/(1+np.exp(-X[te]@b)); ba[te]=np.average(y[tr],weights=A[tr,7]); coef[f'{grp[:7]} {yr}-{hf}']=b.round(2).tolist()
    o={'coefficients (constant, age, strength, swing)':{k:coef[k] for k in list(coef)[-1:]+[k for k in coef if k.startswith('Bitcoin 2025')]}}
    for grp,mask in(('Bitcoin',bt),('ten coins',~bt)):
        k=np.flatnonzero(mask&np.isfinite(pr)); k=k[np.lexsort((A[k,0],A[k,6],A[k,8]))]; ids=(A[k,8]*1000+A[k,6]).astype(int); R=dict(t=A[k,0],y=y[k],mint=pr[k],base=ba[k],trade=ids,seen=np.full(len(k),1e3),need=20,sep=None,ok=np.ones(len(k),bool)); r=M.probability(R,np.ones(len(k),bool))[0]
        a_=pr[k]-ba[k]; e_=y[k]-ba[k]; w=A[k,7]; u=np.array([np.average((a_*e_)[ids==i]) for i in np.unique(ids)]); cq=np.array([day[k][ids==i][0]//91 for i in np.unique(ids)]); 
        z=(a_-np.average(a_,weights=w))*(e_-np.average(e_,weights=w)); z=z/np.sqrt(np.average((a_-np.average(a_,weights=w))**2,weights=w)*np.average((e_-np.average(e_,weights=w))**2,weights=w)); q91=(day[k]//91).astype(int); tot=np.array([(w*z)[q91==b].sum() for b in np.unique(q91)]); nn=np.array([w[q91==b].sum() for b in np.unique(q91)]); se=np.sqrt(((tot-z@w/w.sum()*nn)**2).sum())/nn.sum()
        r=dict(link=float(r['link']),link_error_by_trade=float(r['link_error']),link_error_by_quarter=float(se),skill=float(r['skill']),spoke=r['spoke_share'],trades=len(np.unique(ids)),came=r['rate'])
        f=M.separate(R,np.ones(len(k),bool)); r['confidence']=M.honesty([(pr[k][f],y[k][f])]); g=np.digitize(pr[k],np.quantile(pr[k],[.25,.5,.75])); r['said and came by quarter of forecasts']=[[round(float(np.average(pr[k][g==j],weights=w[g==j])),3),round(float(np.average(y[k][g==j],weights=w[g==j])),3)] for j in range(4)]
        # money: frozen rule against size .5 to 1 by the forecast, and with the "ignore me" rule
        S=FC.silence(R); acc={x:[] for x in('frozen','always listen','listen only when it has earned it')}; kp=[]
        for i,(nm,(off,z_,on,v)) in enumerate(mk and meta.items()):
            m=A[k,8]==i
            if not m.any(): continue
            n=len(z_); full=np.ones((3,n)); t=A[k,0][m].astype(int); mm=np.clip(1+2.5*(pr[k][m]-ba[k][m]),.5,1); full[1,t]=mm; full[2,t]=np.where(S[m],mm,1); _,Hh=book(z_,on,v,.4,365.,.0008 if i==0 else .0015,60,1); ret=C.returns(z_); s0=max(D('2018-01-01') if i==0 else D('2021-01-01'),0)-off
            for j,key in enumerate(acc): w_=Hh*full[j]; x=np.zeros(n); x[1:]=w_[:-1]*ret[1:]; x-=np.abs(np.diff(w_,prepend=0))*((.0008 if i==0 else .0015)+.02*np.nan_to_num(v)); acc[key].append(x[s0:]) 
            tid=np.cumsum((Hh>0)&(np.r_[0,Hh[:-1]]==0))[s0:]; b0=np.bincount(tid,acc['frozen'][-1]); b1=np.bincount(tid,acc['always listen'][-1]); top=np.argsort(-b0)[:max(3,round(.1*len(b0)))]; kp.append((b0[top].sum(),b1[top].sum()))
        L_=min(map(len,acc['frozen'])); Q={a:np.mean([x[-L_:] for x in v],0) for a,v in acc.items()}; r['money, book points a year at equal swing']={a:even(Q[a],Q['frozen'],365) for a in list(Q)[1:]}; r['best tenth of trades kept']=float(sum(b for a,b in kp)/sum(a for a,b in kp)); o[grp]=r
    print(json.dumps(o,indent=1,default=float)); dump('continuation',o)
