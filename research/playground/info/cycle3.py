from ana import *; from core import *; import gen
from ordinary_f import daily,RU
LAWS={x:spec(x,fair(x,.2)) for x in'ABC'}
def bayes(p6,S,s0,cash,V):
    n=len(p6); T=np.r_[switches(p6,960,n-1),n-1]; y=np.zeros(n-1); r=p6[1:]/p6[:-1]-1
    for a,b in zip(T[:-1],T[1:]):
        b=min(b,a+HF); v=V[a:b]; F=filt(r[a:b],v/2,V[a],*S); y[a:b]=policy(F,np.minimum(.4/(v*365**.5),.85),r[a:b]-cash[a:b]/4,v,.2,.02,1.,.2)/100
    m=len(y)//4*4; return y[:m].reshape(-1,4).sum(1)[s0:]
def drift(p6,lo): 
    T=switches(p6,lo,len(p6)-361); V=mint(p6)[1]; return np.array([[np.log(p6[t+4*b]/p6[t+4*a])/V[t]/(b-a) for a,b in((0,3),(3,7),(7,14),(14,30),(30,90))] for t in T]).reshape(-1,5)
out=[]; dr={}
Z={k:[] for k in['mint','A','B','C']}; dd=[]
for s in range(200):
    o=gen.GEN[1](np.random.default_rng([77,1,1,s])); p=np.r_[1.,np.exp(np.cumsum(o.r.ravel()))][::6]; c=np.repeat(o.ir,4); Z['mint'].append(daily(p,{},gen.W0,c)); V=mint(p)[1]; dd.append(drift(p,1200))
    for k in LAWS: Z[k].append(bayes(p,LAWS[k],gen.W0,c,V))
m=np.array(Z['mint'])
for k in LAWS: x=np.array(Z[k]); eq=(x.mean(1)*m.std(1)/np.maximum(x.std(1),1e-9)-m.mean(1))*36500; out.append(dict(where='laboratory 1',law=k,mint=m.mean()*36500,filter=x.mean()*36500,swing=x.std()*1910,gain=eq.mean(),error=eq.std()/len(eq)**.5))
dr['laboratory 1']=np.concatenate(dd); c=np.repeat(R.ir,4); V=mint(P6)[1]; i0=(pd.Timestamp('2015-10-01')-base.RD[0]).days; lo=max(i0,240); m=daily(P6,{},lo,c); n=len(m); rb=np.random.default_rng(3); ix=((rb.integers(0,n,(2000,n//91+1))[:,:,None]+np.arange(91))%n).reshape(2000,-1)[:,:n]
for k in LAWS: x=bayes(P6,LAWS[k],lo,c,V); f=lambda x,m:(x.mean(-1)*m.std(-1)/x.std(-1)-m.mean(-1))*36500; out.append(dict(where='real',law=k,mint=m.mean()*36500,filter=x.mean()*36500,swing=x.std()*1910,gain=float(f(x,m)),error=f(x[ix],m[ix]).std()))
dr['real']=drift(P6,300)
from main import paths
for w in'ABC':
    X=[];wt=np.r_[.2,.8*FM]
    for i,k,P,v0,h,(r,sg,mu,d) in paths(w,.2,1500,3): X.append([mu[4*a:4*b].sum()/v0/(b-a) for a,b in((0,3),(3,7),(7,14),(14,30),(30,90))])
    X=np.array(X).reshape(-1,4,5); dr['world '+w]=np.einsum('ijk,j->ik',X,wt)
O=pd.DataFrame(out).round(2); O.to_csv('out/cycle3_filter.csv',index=False); print(O.to_string()); T=pd.DataFrame([dict(where=k,n=len(x))|{f'days {a}':f'{x[:,j].mean():+.3f} ({x[:,j].std()/len(x)**.5:.3f})' for j,a in enumerate(('0-3','3-7','7-14','14-30','30-90'))} for k,x in dr.items()]); T.to_csv('out/cycle3_drift.csv',index=False); print(T.to_string())
# ---- breakdown formula: real episodes, switch-on to switch-on
def epi(kw): W,V_,TO=mint(P6,**kw); r=P6[1:]/P6[:-1]-1; return 50*W[:-1]*(r-c/4)-50*TO[:-1]*(.0008+.02*np.nan_to_num(V_[:-1],nan=.04))
T=switches(P6,4*i0,len(P6)-1); cut=np.r_[T,len(P6)-1]; E=lambda y:np.array([y[a:b].sum() for a,b in zip(cut[:-1],cut[1:])]); M=E(epi({})); g=M>=np.sort(M)[-13]; win=M>0; L=[]
def be(l,a): return l/(l+a) if a>0 and l>0 else np.nan
for lab,z in(('winners',win),('13 largest',g)):
    for nm,kw in RU.items():
        x=E(epi(kw)); a=(M-x)[z].mean(); l=(x-M)[~z].mean(); L.append(dict(where='real',good=lab,rule=nm,p=z.mean(),G=M[z].mean(),L=-M[~z].mean(),given_up=a,saved=l,breakeven=be(l,a),net=(x-M).mean(),net_se=(x-M).std()/len(M)**.5))
for w in'ABC':
    D,_,_=load(w,.2); Gm,Fm=GF(D,D.mint)
    for nm in RU: a,b=GF(D,D[nm]); L.append(dict(where=w,good='trend',rule=nm,p=.2,G=Gm.mean(),L=-Fm.mean(),given_up=(Gm-a).mean(),saved=(b-Fm).mean(),breakeven=be((b-Fm).mean(),(Gm-a).mean()),net=.2*(a-Gm).mean()+.8*(b-Fm).mean(),net_se=(.2*(a-Gm)+.8*(b-Fm)).std()/len(Gm)**.5))
L=pd.DataFrame(L).round(3); L['size_breakeven']=(L.L/(L.L+L.G)).round(3); L.to_csv('out/formula.csv',index=False); print(len(M)); print(L.to_string())
