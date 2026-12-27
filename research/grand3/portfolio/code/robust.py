"""D5 taken apart: neighbours, costs, reset, delay, lookahead."""
from designs import *; import json
a='2020'; O={}; K0=K.copy()
def d5(looks=SPEEDS,ex=.5,m=1.,idle=None,late=0,ma=200):
    W=W_ex(looks,ma=ma,late=late); M=mint(W,WG,mult=m); w=sum(reg_w(l,ma) for l in looks)/len(looks); r=reg_acct(w,RG,idle,mult=m); s,u=shared(M,W,ex); return (s+(1-ex)*r)[a:],s[a:],r[a:]
base,s,r=d5(); g=lambda x:dict(all=stats(x),since2022=stats(x['2022':]))
O['D5']=g(base)
for n,kw in {'speeds 20 40 80 160':dict(looks=(20,40,80,160)),'speeds 30 60 120':dict(looks=(30,60,120)),'one speed, 30':dict(looks=(30,)),'exchange 30%':dict(ex=.3),'exchange 70%':dict(ex=.7),'double cost':dict(m=2.),'exchange part one day late':dict(late=1),'fund idle money in bills':dict(idle=BL),'without the 200-day rule':dict(ma=0)}.items(): O[n]=g(d5(**kw)[0])
# the two halves put back monthly, not daily
h=np.array([.5,.5]); A=np.c_[(s-0).values/.5,r.values]; out=[]; mth=s.index.month; ex_=(s/.5)
for i in range(len(A)):
    if i and mth[i]!=mth[i-1]: h=np.array([.5,.5])*h.sum()
    v0=h.sum(); h=h*(1+A[i]); out.append(h.sum()/v0-1)
O['halves reset monthly']=g(pd.Series(out,s.index))
rs=np.random.default_rng(9)
f0=X.btc; W0_=W_ex(SPEEDS); cutd=T('2023-01-01'); X.btc=lambda:(lambda b:b.where(b.index<cutd,b*2.3))(f0()); W1_=W_ex(SPEEDS); X.btc=f0; j=int((f0().index<cutd).sum()); O['lookahead: earlier sizes changed by later prices']=float(np.abs(W0_[:,:j]-W1_[:,:j]).max()); O['and later ones do change']=float(np.abs(W0_[:,j:]-W1_[:,j:]).max())
O['links']=dict(halves=float(s.corr(r)),speeds=np.round(pd.DataFrame({l:mint(W_ex((l,)),WG)[a:] for l in SPEEDS}).corr().values,2).tolist())
json.dump(O,open('../out/robust.json','w'),indent=1,default=float)
for k,v in O.items(): print(k,json.dumps(v,default=float))
