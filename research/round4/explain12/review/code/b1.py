from c import *
M=world(); I=inputs(M); d,_=record(M,I); k=(DAYS>=T(LG))&(DAYS<=T(Z)); x=d[k].values
print('CAGR since 10-2015 %.2f vol %.2f arith %.2f | since 2020 %.2f'%(cagr(x),100*x.std()*YR**.5,36500*x.mean(),cagr(d[A:Z].values)))
q=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',index_col=0,parse_dates=True).iloc[:,0]; q=q[q.index<END]; print('funding/yr',(q.groupby(q.index.year).mean()*3*365).round(3).to_dict())
Mf=world('real'); print('actual funding CAGR',cagr(record(Mf,I)[0][k].values).round(2)); print('mean tbill (after .25)',M.ir[k].mean()*365)
# halves
M0=NS(**vars(M)); no=inputs(M,nog=True); nb=inputs(M,nob=True); 
z=DAYS; ir=M.ir; b=record(M,no)[0].values; g=record(M,nb)[0].values; Icash=inputs(M,nob=True,nog=True); c=record(M,Icash)[0].values
B_=(b-c)[k]; G_=(g-c)[k]; print('half BTC: S %.2f vol %.2f arith %.2f; gold S %.2f vol %.2f arith %.2f; cash/idle %.2f; corr %.2f'%(SH(B_),100*B_.std()*YR**.5,36500*B_.mean(),SH(G_),100*G_.std()*YR**.5,36500*G_.mean(),36500*c[k].mean(),np.corrcoef(B_,G_)[0,1]))
a=bix(len(B_)); print('block se: btc %.2f gold %.2f'%(np.std([SH(B_[i]) for i in a[:800]]),np.std([SH(G_[i]) for i in a[:800]])))
y=pd.Series(B_,DAYS[k]); print('btc S by year',y.groupby(y.index.year).apply(lambda v:SH(v.values)).round(2).to_dict())
# four vs one book
p=M.p[::6][:-1]; S=[]; R=[]
for h in range(4): xx,_=rule(p[h::4]); xx=xx[-(len(DAYS)-73):]; S.append(SH(xx)); R.append(xx)
R=np.array(R); print('one-book S (four misaligned, ignore)',np.round(S,2),'mean %.2f; average of four %.2f vol ratio %.3f'%(np.mean(S),SH(R.mean(0)),R.mean(0).std()/R.std(1).mean()))
np.savez(RV+'legs.npz',b=B_,g=G_,x=x)
# walk-forward selection. config grid on four books
pp=M.p[::6]; r6=pp[1:]/pp[:-1]-1; sv=np.nan_to_num(I.vb,nan=.04)
def four(**kw):
    W=np.zeros((4,len(r6)))
    for h in range(4): H=rule(p[h::4],**kw)[1]; W[h]=np.repeat(np.r_[0.,H],4)[4-h:][:len(r6)]
    w=W.mean(0); x=w*r6-w*.03/1460-np.abs(np.diff(w,prepend=0))*(.0008+.02*sv); return np.prod(1+x.reshape(-1,4),1)-1
yrs=DAYS.year.values; LB=[5,7,10,14,20,25,30,40,45,60,75,90,120,150,180,250]
def wf(cfg,nm,obj='S',base=None):
    X=np.array([four(**c) for c in cfg]); ok=np.zeros(len(DAYS),bool); ch=[]; o=np.zeros(len(DAYS)); f=SH if obj=='S' else lambda v:cagr(v)
    for y in range(2017,2026):
        tr=(yrs<y)&(np.arange(len(DAYS))>=72); te=yrs==y; j=int(np.argmax([f(v[tr]) for v in X])); o[te]=X[j][te]; ok|=te; ch.append(str(list(cfg[j].values())))
    bs=four(); pe=np.mean([SH(v[ok]) for v in X]); D=(o-bs)[ok]; aa=bix(ok.sum(),1000); u=o[ok]; w=bs[ok]; se=np.std([SH(u[i])-SH(w[i]) for i in aa])
    print(f'WF {nm} [{obj}] 2017+: chosen S {SH(u):.2f} cagr {cagr(u):.1f}; fixed 30d S {SH(w):.2f} cagr {cagr(w):.1f}; diff {SH(u)-SH(w):+.2f} (se {se:.2f}); grid mean {pe:.2f}; picks {ch}')
    return X
c1=[dict(L=l) for l in LB]
for o in('S','C'): X1=wf(c1,'lookback',o)
c2=[dict(L=l,band=b,tgt=t,brake=q) for l in(10,20,30,45,60,90,120,180) for b in(.1,.2,.3) for t in(.3,.4,.5) for q in(.10,.15,.2,9.)]
for o in('S','C'): X2=wf(c2,'all four settings (288)',o)
kk=np.arange(len(DAYS))>=72
print('full S by lookback',dict(zip(LB,np.round([SH(v[kk]) for v in X1],2))))
# Efron optimism + CSCV
for nm,X in(('lookback',X1),('288',X2)):
    Y=X[:,kk]; n=Y.shape[1]; full=np.array([SH(v) for v in Y]); aa=bix(n,600); op=[]; 
    for i in aa: Yb=Y[:,i]; s=Yb.mean(1)/Yb.std(1)*YR**.5; j=s.argmax(); op.append(s[j]-full[j])
    nul=[]; Y0=Y-Y.mean(1,keepdims=True)+ (full.mean()*Y.std(1)/YR**.5)[:,None]
    for i in aa: Yb=Y0[:,i]; s=Yb.mean(1)/Yb.std(1)*YR**.5; nul.append(s.max()-full.mean())
    from itertools import combinations
    bl=np.array_split(np.arange(n),12); loss=[]; 
    for cmb in combinations(range(12),6):
        tr=np.concatenate([bl[t] for t in cmb]); te=np.concatenate([bl[t] for t in range(12) if t not in cmb]); s=Y[:,tr].mean(1)/Y[:,tr].std(1); u=Y[:,te].mean(1)/Y[:,te].std(1); j=s.argmax(); loss.append(((s[j]-u[j])*YR**.5,(u[j]-u.mean())*YR**.5,(u>=u[j]).mean()))
    print(nm,'best',full.max().round(2),'mean',full.mean().round(2),'sd',full.std().round(2),'| optimism %.2f | luck of max if all truly equal %.2f | CSCV train-test %.2f, test of chosen minus grid mean %.2f, PBO %.2f'%(np.mean(op),np.mean(nul),*np.mean(loss,0)[:2],np.mean([l[2]>.5 for l in loss])))

fx=four(); print('aligned four-book S',SH(fx[kk]).round(2))
print('=== early+late daily single book, WF from 2012, CoinMetrics')
C=pd.read_parquet('/tmp/e8/raw/r4_plan/cm.parquet'); W=C.pivot(index='d',columns='s',values='p').btc.dropna(); assert W.index.max()<END; P=W.values; Y=W.index.year.values
for a,b in(('2010-10','2015-09-30'),('2011','2015-09-30'),('2012','2015-09-30'),('2013','2015-09-30'),('2015-10','2025-06'),('2015-10','2019'),('2020','2025-06'),('2011','2025-06')):
    v=pd.Series(rule(P)[0],W.index)[a:b].values; h=W[a:b].pct_change().dropna().values; ii=bix(len(v),800); print(a,b,'S %.2f (se %.2f) hold S %.2f'%(SH(v),np.std([SH(v[i]) for i in ii]),SH(h)))
for nm,cfg in(('lookback',c1),('288',c2)):
    X=np.array([rule(P,**c)[0] for c in cfg]); o=np.zeros(len(P)); m=Y>=2012
    for y in range(2012,2026): tr=(Y<y)&(np.arange(len(P))>=60); o[Y==y]=X[np.argmax([SH(v[tr]) for v in X])][Y==y]
    b=rule(P)[0]; ii=bix(m.sum(),800); u=o[m]; w=b[m]; print('WF 2012+',nm,'chosen %.2f fixed30 %.2f grid mean %.2f diff %.2f (se %.2f)'%(SH(u),SH(w),np.mean([SH(v[m]) for v in X]),SH(u)-SH(w),np.std([SH(u[i])-SH(w[i]) for i in ii])))
