import pickle,numpy as np,pandas as pd
U=pickle.load(open('/tmp/devil3/unread.pkl','rb')); D=pickle.load(open('/tmp/devil3/doors.pkl','rb'))
NH=212; WU=dict(us=1.,abroad=1.,other=1.,pre=.5,coin2=.1); WD=dict(us=1.,other=1.,coin=.1); yr=1920+np.arange(NH)/2
def series(R,keys,kind):
    """per half-year: sum of contributions and market-years"""
    N=np.zeros(NH);Q=np.zeros(NH)
    for o in R:
        if o['kind']!=kind: continue
        for k in keys:
            if k in o: N+=o[k]/len(keys); Q+=o['days']/len(keys)
    return N,Q
def est(R,keys,W,mask=None):
    mask=np.ones(NH,bool) if mask is None else mask; tot=0;e=np.zeros(NH);sw=0;out={}
    for k,w in W.items():
        N,Q=series(R,keys,k); N=N*mask;Q=Q*mask
        if Q.sum()<30: continue
        m=N.sum()/Q.sum(); r=(N-m*Q)/Q.sum(); h=(r**2).sum()**.5*np.sqrt((Q>0).sum()/max((Q>0).sum()-1,1)); out[k]=f'{m:+.2f} ({h:.2f})'; tot+=w*m; e+=w*r; sw+=w
    return tot/sw,(e**2).sum()**.5/sw,out
def p(n,x): print(f'{n:44s} {x[0]:+.3f} ({x[1]:.3f})',x[2])
if __name__=='__main__':
    for late in'01':
        for dc in'12': p(f'learner less twin, late {late} cost x{dc}',est(U,[f'LB{late}{dc}',f'LG{late}{dc}'],WU))
    for n,R,W in(('unread',U,WU),('doors',D,WD)):
        x=est(R,['SB','SG'],W); d=0;sw=0
        for k,w in W.items():
            q=sum(o['days'].sum()/2*(('DB'in o)+('DG'in o)) for o in R if o['kind']==k); d=d+w*sum(o.get(f,np.zeros(100))/2 for o in R if o['kind']==k for f in('DB','DG'))/q; sw+=w
        p(n+' size by swing v random',x); print('    spread over draws',round((d/sw).std(),3))
        for f in('SB','SG'): p('   '+f,est(R,[f],W))
        p('   against constant size, no costs',est(R,['CB','CG'],W))
        for a,b in((1962,1985),(1985,1995),(1995,2003),(2003,2013),(2013,2019),(2019,2026)):
            m=(yr>=a)&(yr<b); 
            try: p(f'   {a}-{b-1}',est(R,['SB','SG'],W,m))
            except ZeroDivisionError: pass
        p('   before 2019',est(R,['SB','SG'],W,yr<2019)); p('   2019-25 without 2020',est(R,['SB','SG'],W,(yr>=2019)&((yr<2020)|(yr>=2021))))
    # joint scan
    rng=np.random.default_rng(1)
    def comp(R,W):
        z=[];sw=0
        for k,w in W.items():
            N,Q=series(R,['SB','SG'],k); z.append((w,N,Q)); sw+=w
        # value of each half-year: weighted mean over kinds alive, and weight
        v=np.full(NH,np.nan); a=np.zeros(NH); b=np.zeros(NH)
        for w,N,Q in z:
            o=Q>1; a[o]+=w*(N[o]/Q[o]); b[o]+=w
        v[b>0]=a[b>0]/b[b>0]; return v
    vu,vd=comp(U,WU),comp(D,WD); vj=np.nanmean(np.vstack([vu,vd]),0)
    for n,v in(('unread',vu),('doors',vd),('joint',vj)):
        o=np.isfinite(v)&(yr>=1985); x=v[o]; y=yr[o]
        def z(x,s): a,b=x[y>=s],x[y<s]; return (a.mean()-b.mean())/np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b))
        st=range(2005,2022); Z=[z(x,s) for s in st]; i=int(np.argmin(Z)); d=x[y>=2019].mean()-x[y<2019].mean(); q=z(x,2019)
        c=np.mean([min(z(rng.permutation(x),s) for s in st)<=Z[i] for _ in range(5000)])
        Yx=x[:len(x)//2*2].reshape(-1,2); tail=x[len(x)//2*2:]; c2=np.mean([min(z(np.r_[rng.permutation(Yx).ravel(),tail],s) for s in st)<=Z[i] for _ in range(5000)])
        c3=np.mean([z(rng.permutation(x),2019)<=q for _ in range(5000)])
        print(f'{n}: half-year mean all since 1985 {x.mean():+.2f} ({x.std(ddof=1)/len(x)**.5:.2f}); since 2019 {x[y>=2019].mean():+.2f} ({x[y>=2019].std(ddof=1)/13**.5:.2f}); 2019 on less before {d:+.2f} z {q:.2f} one-date p {c3:.3f}; worst start {list(st)[i]} z {Z[i]:.2f}; SCAN p half-years {c:.3f} whole years {c2:.3f}')
        for s in(2003,2009,2013,2019): print('   since',s,round(x[y>=s].mean(),2),end='')
        print()
