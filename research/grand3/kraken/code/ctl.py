"""Controls: the same engine on random-sign tapes made from Binance bars of the 60 days (each minute keeps its size, its direction is drawn), without and with a planted gain of 3% at the sale."""
import sys
from eng import *
from stat3 import epi
U=json.load(open('../out/universe.json'));NM=json.load(open('../out/names.json'));J=json.load(open('../out/days.json'));rng=np.random.default_rng(3);O={'neg':[],'pos':[]}
days=set(J['gate'])
for m in sorted({d[:7] for d in days}):
    Z,b0,src=bin_month(m,[bin_name(NM[k],m) for k in U[m]]);Z=Z.astype('f8');g=gate_month(m)
    for t in np.flatnonzero(g):
        if str(pd.Timestamp(int((t+b0)//1440),unit='D').date()) not in days: g[t]=0
    C,_=carry(Z[:,:,3]);r=np.zeros_like(C);r[:,1:]=C[:,1:]/C[:,:-1]-1;r=np.nan_to_num(r).clip(-.5,.5)*rng.choice([-1,1],r.shape);n=C.shape[0];Y=np.full_like(Z,np.nan);c=100*np.cumprod(1+r,1);o=np.c_[np.full(n,100.),c[:,:-1]]
    ok=np.isfinite(Z[:,:,3]);Y[:,:,0]=np.where(ok,o,np.nan);Y[:,:,3]=np.where(ok,c,np.nan);Y[:,:,1]=np.fmax(Y[:,:,0],Y[:,:,3]);Y[:,:,2]=np.fmin(Y[:,:,0],Y[:,:,3]);Y[:,:,4]=1e6;T=Bars(Y,b0);T.thr=0.
    for k,s in(('neg',None),('pos',.03)):
        for x in run(T,g,np.zeros(C.shape,bool),shift=s): x['t']=x['m']+b0;O[k].append(x)
S={}
for k,v in O.items():
    r=pd.DataFrame(v);r['date']=pd.to_datetime(r.t*60,unit='s').dt.floor('D');r['raw']=r.px/r.e-1
    for f in FORMS:
        for c in(.0085,.012): z=r[r.form==f];S[f'{k} {f} {c}']=dict(epi(z,z.w*(z.raw-c),sorted(days)),raw=100*z.raw.mean(),n=len(z));print(k,f,c,S[f'{k} {f} {c}'],flush=True)
json.dump(S,open('../out/controls.json','w'))
