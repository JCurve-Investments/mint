"""The used-up past, and other real markets. python3 -B past2.py -> out/past.csv, out/transfer.csv, out/crash_real.json"""
from train import *
import run,json
calendar(RD); run.DT=len(RD); X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None); J=JOBS['dev']|{'N':dict(crash=0.),'C1P':dict(C1=-1.),'small':dict(k=.7),'F1L':C_['F1L'],'F1L2':C_['F1L2']}; out=[]
for tag in('3%','real'):
    M=NS(**vars(REAL)) if tag=='3%' else eng.world('real'); c={}; Q={k:one2(M,X0,'6',s,c) for k,s in J.items()}; p=M.p[::24]; rr=p[1:]/p[:-1]-1; ep=winners(Q['6'][1],p)
    for a in('2020-01-01','2015-10-01'):
        on=(RD>=pd.Timestamp(a))&(RD<=pd.Timestamp('2025-06-26')); i0=np.flatnonzero(on)[0]; ir=M.ir[on]; ix=eng.cb(on.sum(),1000,seed=11); E=[e for e in ep if e[0]>=i0]; top=sorted(E,key=lambda e:-e[2])[:max(len(E)//10,1)]; y=Q['6'][0][on]
        g=lambda x,y,c:(lambda q:cagr(c+q*(x-c)-np.maximum(q-1,0)*.015/365)-cagr(y))((lambda q:q[...,None] if np.ndim(q) else q)((y-c).std(-1)/np.maximum((x-c).std(-1),1e-12)))
        for k in J:
            x=Q[k][0][on]; z=g(x[ix],y[ix],ir[ix]) if k!='6' else np.zeros(3); gg=50*Q[k][1]*rr; q=(y-ir).std()/(x-ir).std(); out.append(dict(funding=tag,start=a[:4],name=k,ret=cagr(x),fall=fall(x),eq=g(x,y,ir),err=z.std(),fall_eq=fall(scaled(x,ir,q)),kept=100*sum(gg[e[0]:e[1]].sum() for e in top)/sum(e[2] for e in top),losers=sum(gg[e[0]:e[1]].sum() for e in E if e[2]<0)))
D=pd.DataFrame(out); D.to_csv('out/past.csv',index=False,float_format='%.3f'); print(D[D.funding=='3%'].round(2).to_string()); print(D[(D.funding=='real')][['start','name','ret','fall','eq','err']].round(2).to_string())
# crash orders on the real crash days since 2020
k=REAL.kd[RD>=pd.Timestamp('2020-01-01')]; O=dict(days=int((k!=0).sum()),losing=int((k<0).sum()),under_1pct=int((k<-.01).sum()),worst=float(k.min()),year=float(k.sum()/5.48))
for lim in(-.002,-.01,-.03):
    for d in(2,5,10,20): cr=crashrest(k,d,lim)/.1; O[f'rest {d} days after {lim}']=round(100*float((k*(cr-1)).sum()/5.48*.1),3)
print(O); json.dump(O,open('out/crash_real.json','w'),indent=1)
# other markets, daily closes
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<eng.END)&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]; C=eng.cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')); mk={c:(C[c].dropna(),365.,.4,'coins') for c in C if c not in('BTC','BTCUSDT')}
for m,g_ in Y.groupby('m'):
    s=g_.set_index('date').adj.where(lambda x:x>0).dropna(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk[m]=(s,252.,.12,'others')
def r(s,ppy,tgt,C1=0,**o):
    p=s.values.astype(float); v=eng.evol(p); z=np.zeros(len(p)); z[30:]=p[30:]/p[:-30]-1; H=book2(p,z,v,fast(p,v,C1),roll(p,200),tgt,ppy,True,True,False,tup(o)); x=np.clip(np.r_[0,p[1:]/p[:-1]-1],-.95,3); return pd.Series(np.r_[0,H[:-1]]*x-np.abs(np.diff(np.r_[H,H[-1]]))*(.0008+.02*np.nan_to_num(v,nan=.04)),s.index)
V={k:J[k] for k in('6','F1','R1','S1','C1','C1S','C1P','F1R')}|{'R2':C_['R2'],'F2':C_['F2'],'F1L':C_['F1L']}; A={k:{} for k in V}
for m,(s,ppy,tgt,kind) in mk.items():
    if r(s,ppy,tgt).std()==0: continue
    for k,o in V.items(): y=r(s,ppy,tgt,**o); A[k][m]=y/y.std()/ppy**.5
T_=[]
for kind,ppy in(('coins',365),('others',252)):
    ms=[m for m in A['6'] if mk[m][3]==kind]; B=pd.DataFrame({m:A['6'][m] for m in ms})
    for k in V: d=(pd.DataFrame({m:A[k][m] for m in ms})-B).mean(axis=1).dropna().sort_index(); z=d.values[eng.cb(len(d),2000,91,5)].mean(1)*ppy; T_.append(dict(markets=kind,n=len(ms),name=k,sharpe=pd.DataFrame({m:A[k][m] for m in ms}).mean().mean()*ppy,gain=d.mean()*ppy,err=z.std()))
T_=pd.DataFrame(T_); T_.to_csv('out/transfer.csv',index=False,float_format='%.4f'); print(T_.round(3).to_string())
