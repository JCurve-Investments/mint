"""Own rebuild: link needed for five-day sizing on the Bitcoin half; T-bill fault in shares.py; devil arithmetic."""
import numpy as np,pandas as pd
b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True)
r=b.close.pct_change(); ex=b.e1-b.tb
for k in(-1,0,1): print('align shift',k,round((b.held*(r.shift(k)-b.tb)).corr(ex),3))
k=max((-1,0,1),key=lambda k:(b.held*(r.shift(k)-b.tb)).corr(ex)); u=(r.shift(k)-b.tb).fillna(0).values; h=b.held.values; x=.5*ex.fillna(0).values
from scipy.stats import norm,rankdata
def need(cap,cost,name,rng=np.random.default_rng(3)):
    seg=[];t=0
    while t<len(h)-5:
        if h[t]>.01: seg.append(t); t+=5
        else: t+=1
    seg=np.array(seg); J=seg[:,None]+np.arange(5); d=.5*h[J]*u[J]; D=d.sum(1); z=norm.ppf((rankdata(D)-.5)/len(D)); z/=z.std(); base=x.mean()*36500; s0=x.std(); G={}
    for rho in(0,.02,.03,.04,.05,.06,.08,.1):
        best=[]
        for lev in(.1,.25,.5,1,2,99):
            g=[]
            for _ in range(150):
                q=rho*z+(1-rho**2)**.5*rng.standard_normal(len(z)); A=np.clip(lev*q,-1,1)
                hi=np.ones_like(A)*9 if not cap else 1/np.maximum(h[seg],1e-9)-1; A=np.minimum(A,hi); y=x.copy(); y[J]+=A[:,None]*d; 
                if cost: y[seg]-=cost*.5*h[seg]*np.abs(np.diff(np.r_[0,A]))
                g.append(y.mean()*s0/y.std()*36500-base)
            best.append(np.mean(g))
        G[rho]=max(best)-0
    v=np.array(list(G.values())); v=v-max(v[0],0) ; kk=np.array(list(G)); v2=np.maximum.accumulate(v); print(name,'decisions a year %.1f'%(len(seg)/len(h)*365),{a:round(c,2) for a,c in zip(kk,v)},'link for +.5: %.3f, +1: %.3f'%(np.interp(.5,v2,kk),np.interp(1,v2,kk)))
need(False,0,'free, may double'); need(False,.001,'with .1% cost of changes'); need(True,.001,'cost, holding at most 1')
# T-bill fault
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y['date']=pd.to_datetime(y.date); y=y[y.date<'2025-07-01']; tb=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100
for m in('ZT=F','ZF=F','ZN=F','GC=F','ES=F','6J=F'):
    s=y[y.m==m].set_index('date').c.dropna(); s=s[s>0]; t=s.pct_change().iloc[1:]; i=tb.reindex(s.index,method='ffill').fillna(.03).shift(1).iloc[1:]*np.diff(s.index.values).astype('timedelta64[D]').astype(float)/365
    if len(t): print(m,s.index[0].year,'reward of holding: raw futures %.2f, with T-bills taken off %.2f'%(t.mean()/t.std()*252**.5,(t-i).mean()/t.std()*252**.5))
# devil
S,V=.85,.127; 
for d in(.005,.01): n=S+d/V; s=(n*n-S*S)**.5; print('d',d,'own',round(s,3),'years clue',round(7.849/s**2),'MINT v MINT',round(7.849/(d/((2*(1-S/n))**.5*V))**2),'8 markets',round(7.849/s**2/8,1))
# are typical fall and losing years one measure? same reward, different SHAPE
g=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); I=pd.date_range('2015-10-01','2025-06-30'); xm=(.5*ex.reindex(I).fillna(0)+.5*(g.e1-g.tb).reindex(I).fillna(0)).values.copy(); xm-=xm.mean(); sw=xm.std()*365**.5; rng=np.random.default_rng(7); N=3000;T=3650;L=91
st=rng.integers(0,len(xm)-L,(N,T//L+1)); H=(xm[(st[:,:,None]+np.arange(L))].reshape(N,-1)[:,:T]/sw).astype('f4'); mu=.52*.85*sw/365; 
def fl(r): w=np.cumprod(1+r,1); return 100*np.median((1-w/np.maximum(np.maximum.accumulate(w,1),1)).max(1)),100*(np.prod(1+r.reshape(N,10,365),2)<1).mean()
Z=(rng.standard_normal(H.shape)/365**.5).astype('f4'); R=[]
def sysm(q,jump,nm):
    tot=(.85**2+q*q)**.5; v=.52*.85*sw/tot; inc=Z.copy()
    if jump:  # steady income, a loss of `jump` yearly swings once in ten years on average, spread on MINT's worst 91-day... joint day
        m=H.reshape(N,-1); roll=np.argmin(m,1); hit=np.zeros_like(Z); hit[np.arange(N),roll]=-jump; inc=Z*(1-.3)**.5+hit+jump/10/365
    o=fl((.04/365+mu+v*(.85/tot*H+q/tot*inc)).astype('f8')); R.append(o); print('  %-44s typical fall %.2f losing years %.2f'%(nm,*o)); return o
for q in(0,.3,.5): sysm(q,0,f'unlinked income {q}')
for q,j in((.3,1),(.3,3),(.5,1),(.5,3)): sysm(q,j,f'income {q}, joint loss {j} swings a decade')
# same reward, slow (trending) against quick losses: reshuffle days
P=rng.permuted(H,axis=1); R.append(fl(.04/365+mu+.52*sw*P.astype('f8'))); print('  days shuffled (same reward, no clusters)',R[-1]); 
W=np.repeat(rng.standard_normal((N,T//365)),365,1)*.5/365; R.append(fl(.04/365+mu+.52*sw*(H*.87+W).astype('f8'))); print('  year-long good and bad spells, same swing',R[-1])
print('link over all these systems',np.corrcoef(np.array(R).T)[0,1].round(2),'over the three reward-only ones',np.corrcoef(np.array(R[:3]).T)[0,1].round(3),'over those with one reward-.85 (first, shuffled, spells)',[R[0],R[-2],R[-1]])
