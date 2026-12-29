"""the shrinking size and the best alarms against a smaller E1 at the same typical and the same bad fall; and in made-up markets that were not re-centred"""
from watchlib import *; M=world(); r0,l,e,c=base(M); x0=(r0-M.ir)[ON['2015-10-01']]; SD0=x0.std(); Z0=(x0-x0.mean())/SD0; wx=pickle.load(open('/tmp/lpwork/worlds_x.pkl','rb')); ZW=np.concatenate([(v-v.mean())/v.std() for v in wx.values()])
g=np.random.default_rng(47202); x,z,st,ES,SH=play(draw(Z0,6000,days,g),np.full((1,days),a1)); cal={(k,lev):(np.quantile(s.max(1),1-lev),np.median(s[:,24:])) for k,s in st.items() for lev in(.1,.5)}
for k,v in cal.items(): print(k,np.round(v,3))
WTS=dict(stays=.5,halves=.15,dies=.1,fades=.15,returns=.1); N=2000; ks=np.arange(.3,1.01,.05); out=[]
for sn,ZZ,al in(('E1 days',Z0,.85),('made-up markets',ZW,.85),('E1 days, true 1.7',Z0,1.7)):
    A={}
    for kd in WTS:
        S,t=path(kd,N,g,al); x,z,st,ES,SH=play(draw(ZZ,N,days,g),S); P={'shrink':np.c_[np.ones(N),np.clip(ES/a1,0,1)[:,:-1]]}
        for k in('fall','cusum','year'): thr,med=cal[k,.5]; P[k+' 50%']=pos(st[k],thr,(thr+med)/2)
        f=lambda r:falls(r+IR)[0].max(1)*100
        A[kd]={'const':[(x.mean(1)*k*36500,f(k*x),k*x.std(1)) for k in ks]}|{k:((np.repeat(p,B,1)*x).mean(1)*36500-100*np.abs(np.diff(p,axis=1)).sum(1)*.001/10,f(np.repeat(p,B,1)*x),(np.repeat(p,B,1)*x).std(1)) for k,p in P.items()}
    for q in('shrink','fall 50%','cusum 50%','year 50%'):
        for scope,ws in(('mixture',WTS),('stays',{'stays':1.}),('dies',{'dies':1.})):
            def g_(b):                                          # b: which simulations
                mix=lambda e,fn:sum(w*fn(e(kd)) for kd,w in ws.items()); med=lambda a:np.median(a[1][b]); bad=lambda a:np.quantile(a[1][b],.9); ret=lambda a:a[0][b].mean(); sw=lambda a:a[2][b].mean()
                Cn=[(mix(lambda kd:A[kd]['const'][j],ret),mix(lambda kd:A[kd]['const'][j],med),mix(lambda kd:A[kd]['const'][j],bad),mix(lambda kd:A[kd]['const'][j],sw)) for j in range(len(ks))]; Cn=np.array(Cn); R=[mix(lambda kd:A[kd][q],fn) for fn in(ret,med,bad,sw)]; return [R[0]]+[R[0]-np.interp(R[i],Cn[:,i],Cn[:,0]) for i in(3,1,2)]+[R[1],R[2]]
            v=g_(slice(None)); e_=np.std([g_(slice(i*200,i*200+200)) for i in range(10)],0)/10**.5; out.append(dict(source=sn,rule=q,scope=scope,excess=v[0],eq_swing=v[1],e1=e_[1],eq_typical_fall=v[2],e2=e_[2],eq_bad_fall=v[3],e3=e_[3],fall=v[4],bad_fall=v[5]))
O=pd.DataFrame(out); pd.set_option('display.width',220,'display.max_columns',30); print(O.round(2).to_string()); O.round(3).to_csv('out/watch_money.csv',index=False)
# not re-centred: E1 in the 28 made-up market kinds, three years each, chained in random order into nine-year histories
D=[]; keys=list(wx); g=np.random.default_rng(47404); nd=(1092//B)*B; res=[]
for kind,pick in(('any kind of market',keys),('ordinary kinds',[k for k in keys if k[0][0]=='o'])):
    XX=np.stack([np.concatenate([wx[pick[i]][:nd] for i in g.integers(0,len(pick),3)]) for _ in range(1500)]); n=XX.shape[1]; T_=n//B; import watchlib as wl; wl.T_=T_; xm=XX.reshape(len(XX),T_,B).sum(2); zz=xm/(SD*B**.5); Fd=falls(XX+IR)[0][:,B-1::B]; cs=np.c_[np.zeros(len(XX)),np.cumsum(xm,1)]; x12=np.ones((len(XX),T_)); x12[:,11:]=cs[:,12:]-cs[:,:-12]; st,ES,SH=wl.stats(zz,Fd,x12); f=lambda r:falls(r+IR)[0].max(1)*100; Cn=np.array([((k*XX).mean()*36500,np.median(f(k*XX)),np.quantile(f(k*XX),.9),(k*XX).std(1).mean()) for k in ks])
    for q,p in(('shrink',np.c_[np.ones(len(XX)),np.clip(ES/a1,0,1)[:,:-1]]),)+tuple((k+' 50%',pos(st[k],cal[k,.5][0],sum(cal[k,.5])/2)) for k in('fall','cusum','year')):
        y=np.repeat(p,B,1)*XX; R=(y.mean()*36500,np.median(f(y)),np.quantile(f(y),.9),y.std(1).mean()); res.append(dict(kind=kind,rule=q,size=p.mean(),excess=R[0],on=XX.mean()*36500)|{n_:R[0]-np.interp(R[i],Cn[:,i],Cn[:,0]) for n_,i in(('eq_swing',3),('eq_typical_fall',1),('eq_bad_fall',2))}|dict(fall=R[1],on_fall=np.interp(1,ks,Cn[:,1])))
res=pd.DataFrame(res); print(res.round(2).to_string()); res.round(3).to_csv('out/watch_money_worlds.csv',index=False)
