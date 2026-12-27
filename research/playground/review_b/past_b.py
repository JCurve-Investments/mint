import sys; sys.path.insert(0,'/home/user/mint/research/academy'); sys.path.insert(0,'/home/user/mint/research/playground/review_b')
import base,pandas as pd; from v import *
M=base.REAL; RD=base.RD; assert RD[-1]<pd.Timestamp('2025-07-01'); p6=M.p[::6]; nd=len(RD); ir=np.asarray(M.ir)
# own gold half: 50-day average above 200-day, 12% yearly target, decided at a close, next day earned
g=M.g; gv=g.values; e=pd.Series(gv); on=(e.rolling(50).mean()>e.rolling(200).mean()).values; vg=(np.log(e).diff()**2).ewm(halflife=20).mean().values**.5; h=0.; H=np.zeros(len(gv))
for i in range(len(gv)):
    w=min(.12/(vg[i]*252**.5),.85) if on[i] and vg[i]>0 else 0.
    if abs(w-h)>.2 or (w==0)!=(h==0): h=w
    H[i]=h
gr=pd.Series(np.r_[0,.5*(H[:-1]*(gv[1:]/gv[:-1]-1)-np.abs(np.diff(np.r_[0,H[:-1]]))*.0005)],g.index); hold=pd.Series(np.r_[0,H[:-1]],g.index).reindex(RD).ffill().fillna(0).values; G=gr.reindex(RD).fillna(0).values-.5*hold*(ir+.004/365)
def acct(crash=None,**k): W,V=four(p6,**k); x=btc_excess(p6,W,V); kd=.1*np.asarray(M.kd)*(1 if crash is None else crash); return ir[:nd]+x[:nd]+G+kd,W
kd=np.asarray(M.kd); rest=np.ones(nd)
for d in np.flatnonzero(kd<-.01): rest[d+1:d+6]=0
if __name__=='__main__':
    R={'6':acct(),'strict words':acct(strict=True),'F1':acct(f1=True),'C1':acct(c1=True),'C2':acct(rest),'no brake':acct(brake=9.),'no 200':acct(usema=False)}
    y6,W6=R['6']; P=p6[::4]; r1=P[1:]/P[:-1]-1; dw=lambda W:W[:4*nd].reshape(-1,4).mean(1)
    for a in('2020-01-01','2015-10-01'):
        s=(RD>=pd.Timestamp(a))&(RD<=pd.Timestamp('2025-06-26')); i0=np.flatnonzero(s)[0]; f=ir[s]; y=y6[s]; b=dw(W6)>0; d=np.diff(np.r_[0,b.astype(int),0]); ep=[(u,v) for u,v in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if u>=i0]; pr=lambda W:np.array([(50*dw(W)[u:v]*r1[u:v]).sum() for u,v in ep]); b0=pr(W6); top=np.argsort(-b0)[:max(len(b0)//10,1)]
        for k,(x,W) in R.items():
            x=x[s]; o=pr(W); z=[]
            for L in(60,91): ix=cb(len(x),1500,L); z.append(eq(x[ix],y[ix],f[ix]).std() if k!='6' else 0)
            c=(y-f).std()/(x-f).std(); small=lambda q:f+q*(y-f); qq=np.linspace(.3,1.3,201); qf=qq[np.argmin([abs(fall(small(q))-fall(x)) for q in qq])]
            print(a[:4],f'{k:12s} ret {cagr(x):6.2f} fall {fall(x):5.2f} eq {float(eq(x,y,f)):6.2f} noloan {float(eq(x,y,f,False)):6.2f} err {z[0]:.2f}/{z[1]:.2f} | size same swing {1/c:.2f}: 6 gives {cagr(small(1/c)):.2f}/{fall(small(1/c)):.2f}; same fall size {qf:.2f}: {cagr(small(qf)):.2f} | winners kept {100*o[top].sum()/b0[top].sum():.0f}% losers {o[b0<0].sum():.1f} winners {o[b0>0].sum():.1f} net {o.sum():.1f} n {len(b0)}')
    print('C2 trigger days',(kd<-.01).sum(),'since 2020',(kd[RD>='2020']<-.01).sum(),'min',kd.min(),'days before 2020 nonzero',(kd[RD<'2020']!=0).sum())
