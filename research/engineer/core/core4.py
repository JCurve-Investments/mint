"""Forecasts: every candidate, several horizons, worst year, inside-day add-on; own statistics (not sim.go)."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from sim import *
OX=REP+'engineer/core/out/'; M=world(); I=allin(M); S=shapes(M,I); P=past(M,I,share9=.58)
N=['1','2','3','4','5','6']; W=np.array([vec(W_[n]) for n in N],'f4'); rng=np.random.default_rng(20261226); B,NN=400,3650; H=(365,1095,2008,3650); st={(n,h):[] for n in N for h in H}; wy={n:[] for n in N}; f_=lambda y:(lambda e:100*(1-e/np.maximum(np.maximum.accumulate(e,1),1)).max(1))(np.cumprod(1+y,1,dtype='f8'))
for c in range(25):
    x,ir=draw(S,np.random.default_rng([77,c]),B,NN,mid=14.,sd=5.8)
    for i,n in enumerate(N):
        nz=np.flatnonzero(W[i]); y=ir.astype('f8'); 
        for s in nz: y=y+W[i,s]*x[s]
        for h in H: st[n,h].append(np.c_[100*(np.exp(np.log1p(y[:,:h]).sum(1)*365/h)-1),f_(y[:,:h])])
        q=100*np.expm1(np.log1p(y[:,:1825]).reshape(B,5,365).sum(2)); wy[n].append(np.c_[q.min(1),(q>0).sum(1)])
# inside the day: past days with their own lows, block-drawn
D=pd.date_range(A,Z); i0=DAYS.get_loc(T(A)); ix=cb(len(D),1500,seed=3); add={}
for n in N:
    r=P[n].r[D].values; lo=np.asarray(P[n].low)[i0:i0+len(D)]; add[n]=np.median([lowfall(r[j],lo[j])-fall(r[j]) for j in ix[:600]])
out=[]
for (n,h),v in st.items():
    v=np.concatenate(v); q=lambda c,p:np.quantile(v[:,c],p); o=dict(id=n,candidate=NAMES[n],years=round(h/365,1),pess=q(0,.1),central=q(0,.5),opt=q(0,.9),lo5=q(0,.05),hi95=q(0,.95),p_loss=100*(v[:,0]<0).mean(),p30=100*(v[:,0]>=30).mean(),fall=q(1,.5),fall_1in10=q(1,.9),fall_1in20=q(1,.95),fall_in_day=q(1,.5)+add[n],p_30_1=100*((v[:,0]>=30)&(v[:,1]<=1)).mean(),p_fall10=100*(v[:,1]<=10).mean())
    if h==2008: w=np.concatenate(wy[n]); o|=dict(worst_year_of_5=np.median(w[:,0]),worst_year_1in10=np.quantile(w[:,0],.1),all5_up=100*(w[:,1]==5).mean())
    out.append(o)
O=pd.DataFrame(out); O.to_csv(OX+'forecast.csv',index=False,float_format='%.2f'); pd.set_option('display.width',250,'display.max_columns',30); print(O.drop(columns='candidate').round(1).to_string()); print(add)
