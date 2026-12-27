"""Controls: the same engine on random-sign tapes made from Binance bars of the 60 days (each minute keeps its size, its direction is drawn), without and with a planted gain of 3% at the sale."""
import sys
from eng import *
from stat3 import epi
from runk import chains
U=json.load(open('../out/universe.json'));NM=json.load(open('../out/names.json'));J=json.load(open('../out/days.json'));rng=np.random.default_rng(3);O={'neg':[],'pos':[],'pos6':[]}
days=set(J['gate'])
for m in sorted({d[:7] for d in days}):
    Z,b0,src=bin_month(m,[bin_name(NM[k],m) for k in U[m]]);Z=Z.astype('f8');g=gate_month(m)
    for t in np.flatnonzero(g):
        if str(pd.Timestamp(int((t+b0)//1440),unit='D').date()) not in days: g[t]=0
    # only the chosen days of the month, padded; every minute cut into 20 steps of random direction
    C,_=carry(Z[:,:,3]);r=np.zeros_like(C);r[:,1:]=np.log(C[:,1:]/C[:,:-1]);r=np.nan_to_num(r).clip(-.4,.4)
    for ch in chains([d for d in days if d[:7]==m]):
        lo=int(pd.Timestamp(ch[0]).value//10**9//60)-b0-200;T=1440*((pd.Timestamp(ch[-1])-pd.Timestamp(ch[0])).days+1)+800;n=len(C);X=[]
        for i in range(n):
            z=np.zeros(T);q=r[i,lo:lo+T];z[:len(q)]=q;u=(np.abs(z)[:,None]/20**.5*rng.choice([-1,1],(T,20))).ravel();p=100*np.cumprod(1+u);X.append((np.arange(T*20)*3.+1.5,p,np.full(T*20,1e3),np.ones(T*20,bool)))
        gg=np.zeros(T,bool);gg[:min(T,len(g)-lo)]=g[lo:lo+T];tp=Trades(X,T,lo+b0,X[0][0])
        for k,s in(('neg',None),('pos',.03),('pos6',.06)):
            for x in run(tp,gg,np.zeros((n,T),bool),shift=s): x['t']=x['m']+b0+lo;O[k].append(x)
S={}
for k,v in O.items():
    r=pd.DataFrame(v);r['date']=pd.to_datetime(r.t*60,unit='s').dt.floor('D');r['raw']=r.px/r.e-1
    for f in FORMS:
        for c in(.0085,.012): z=r[r.form==f];S[f'{k} {f} {c}']=dict(epi(z,z.w*(z.raw-c),sorted(days)),raw=100*z.raw.mean(),n=len(z));print(k,f,c,{a:round(float(b),4) for a,b in S[f'{k} {f} {c}'].items()},flush=True)
json.dump({k:{a:float(b) for a,b in v.items()} for k,v in S.items()},open('../out/controls.json','w'))
