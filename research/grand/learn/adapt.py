"""Part 3: adaptive learners against their frozen copies, version B, scaled return."""
import sys; sys.path.insert(0,'/home/user/w/r/research/grand/learn'); from targets import *
def run(z,shrink=4,swap=False,ver='B',cm=1.,ref=.10,y=None,X=None):
    X,yy,ok=view(z,ver,X); y=yy if y is None else np.where(ok,y,np.nan); T,N,K=X.shape; X=np.concatenate([X,ok[...,None]*1.],2); tr=z['train']^swap; yrs=z['date'].year.values; t0=int(np.argmax(yrs>=2005))
    A,c=lib.moments(X[:,tr],np.clip(y[:,tr],-3,3)); lag=lambda W:np.vstack([W[:1]*0,W[:-1]])   # last outcome not finished at decision time
    W={k:lag(lib.fit(k,A,c,t0-1,shrink=shrink)) for k in ['frozen','expanding','rolling','forget','forget1','detector']}
    v=np.where(np.isfinite(z['v']),z['v'],1.); live=ok&~tr; ltr=ok&tr; hd=lambda w:lib.hold(lib.predict(X,w),v,z['cost'],ref); H={k:hd(w) for k,w in W.items()}
    E=['frozen','expanding','forget','forget1']; Hs=[np.where((yrs<2005)[:,None],H['expanding'],H[e]) if e=='frozen' else H[e] for e in E]+[0*H['frozen']]
    G=np.stack([pay(z,h,y,ltr,ver,cm) for h in Hs],1); p=np.ones(5)/5; PW=np.zeros((T,5))
    for t in range(T):
        PW[t]=p
        if t>=1:
            q=G[:t,:-1]; q=q[q!=0]; sd=q.std() if len(q)>24 else np.inf; p=p*np.exp(np.clip(.3*G[t-1]/sd,-3,3)); p/=p.sum(); p=(1-.02/12)*p+.02/12/5
    # PW[t] uses outcomes to t-2 because p is advanced after being stored
    H['mixture']=sum(PW[:,[i]]*h for i,h in enumerate(Hs)); H.pop('forget1'); o={}; P=lambda h:pay(z,h,y,live,ver,cm)[t0:]
    for k in ['expanding','rolling','forget','mixture','detector']:
        stop=hd(np.repeat(W[k][[t0]],T,0)) if k!='mixture' else sum(PW[t0,i]*(hd(np.repeat(W[e][[t0]],T,0)) if e else 0) for i,e in enumerate(E+[None])); o[k]=(P(H[k]),P(stop),float(np.abs(H[k][t0:][live[t0:]]).mean()),float(np.abs(stop[t0:][live[t0:]]).mean()))
    return o,P(H['frozen']),W,t0
def table(*a,**k):
    o,f,W,t0=run(*a,**k); r=dict(frozen=stats(f))
    for n,(x,s,u,w) in o.items(): r[n]=dict(own=stats(x) if x.std()>0 else 'never active',stopped=stats(s) if s.std()>0 else 'never active',gap=diff(x,s)[0] if x.std()+s.std()>0 else None,active=[round(u,3),round(w,3)])
    return r,W,t0
if __name__=='__main__':
    z=load(); O={}
    for n,k in dict(main={},hurdle0=dict(shrink=0),hurdle9=dict(shrink=9),swapped=dict(swap=True),version_A=dict(ver='A'),costs_x2=dict(cm=2.),costs_0=dict(cm=0.),ref_05=dict(ref=.05)).items():
        O[n],W,t0=table(z,**k); print(n,'frozen',O[n]['frozen']['sharpe'],' | '.join(f"{a}: {b['own']['sharpe'] if b['own']!='never active' else 0:+.2f} vs {b['stopped']['sharpe'] if b['stopped']!='never active' else 0:+.2f} gap {b['gap']['gap']:+.2f}({b['gap']['se']:.2f}) p{b['gap']['p']} act{b['active']}" for a,b in O[n].items() if a!='frozen'))
        if n=='main': print(np.round(W['detector'][[t0,t0+60,t0+120,t0+180,-1]],3)); O['weights_detector']={str(z['date'][t])[:10]:np.round(W['detector'][t],4).tolist() for t in (t0,t0+60,t0+120,t0+180,len(z['date'])-1)}
    print(json.dumps(O['main']['detector'])); json.dump(O,open(R+'adapt.json','w'),indent=1)
