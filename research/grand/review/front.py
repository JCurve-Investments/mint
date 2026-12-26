"""Attack on the frontier: own mix, own Sharpe simulation, own oracle reader, own F1. MINT itself comes from dd.py."""
import sys,json,time;sys.path[:0]=["/home/user/w/dd/research/dd","/home/user/w/r/research/grand/review"]
import dd; from dd import real,mint,account,panel_base,panel_ret,_book,btc_vol; import numpy as np,pandas as pd
R={};M=real(.03);assert M.days.max()<pd.Timestamp('2025-07-01');m=mint(M);full=account(M,m,parts=True);r=full.total;tb=pd.Series(np.maximum(M.ir,0),M.days).reindex(r.index)
def S(x,t=None):
    x=np.asarray(x);e=np.r_[1,np.cumprod(1+x)];o=dict(cagr=100*(e[-1]**(365/len(x))-1),fall=100*(1-e/np.maximum.accumulate(e)).max())
    if t is not None: z=x-np.asarray(t);o['sharpe']=z.mean()/z.std()*365**.5
    return {k:round(float(v),2) for k,v in o.items()}
I=pd.read_pickle('inc_fixed.pkl').reindex(r.index)
R['tbill_series_2022on']=[S(tb['2022':]),S(I.t['2022':])]
B={'T-bills':tb}|{k:I[k] for k in('theirs','fixed','fixed_cost','notop')}
for a in('2020','2022'): R['mix60_'+a]={k:S((.6*r+.4*z)[a:],tb[a:]) for k,z in B.items()}
R['mix60_no2020_21gain_years']={k:{y:round(100*float((1+(.6*r+.4*z)[str(y)]).prod()-1),1) for y in range(2020,2026)} for k,z in B.items()}
def blk(x,n=4000,L=91,seed=7):
    x=np.asarray(x);g=np.random.default_rng(seed);k=len(x)//L+1;c=np.r_[0,np.cumsum(np.r_[x,x[:L]])];s=g.integers(0,len(x),(n,k));return 100*365*((c[s+L]-c[s]).sum(1)/(k*L)).std()
for a in('2020','2022'):
    for k in('fixed','fixed_cost'): d=.4*(I[k]-tb)[a:];R[f'mix_gain_{k}_{a}']=[round(100*365*d.mean(),2),round(float(blk(d)),2)]
# Sharpe needed: grid, own sampler, fall also on the T-bill part
g=np.random.default_rng(99);n=1200;need={}
for T in(5.5,10):
    W=g.standard_normal((n,int(T*365)),dtype=np.float32)
    for X in(.01,.05,.10):
        best=None
        for sh in np.arange(1.2,10,.1):
            k=np.log(1.3/1.03);disc=sh*sh-2*k
            if disc<0: continue
            v=sh-disc**.5
            e=np.cumsum(np.log(1.03)/365+k/365+v/365**.5*W,1);f=np.median(1-np.exp((e-np.maximum(np.maximum.accumulate(e,1),0)).min(1)))
            if f<X: best=round(float(sh),1);break
        need[f'<{int(100*X)}% {T}y']=best
R['need30']=need
# oracle: own reader
w0=np.array(m['wb']) if np.ndim(m['wb'])==1 else None; bk=M.books.copy();p=M.p6;tr=[]
for h in range(4):
    on=(bk[h]>0).astype(int);a=np.flatnonzero(np.diff(np.r_[0,on])==1);z=np.flatnonzero(np.diff(np.r_[on,0])==-1)+1
    for i,j in zip(a,z): tr.append((h,i,j,float((bk[h][i:j]*M.r6[i:j]).sum()-.0016*bk[h][i:j].max())))
R['trades']=dict(n=len(tr),won=float(np.mean([t[3]>0 for t in tr])))
def rd(q,g,win=40):
    ok=g.random(4*M.n//win+1)<q;W=bk.copy()
    for h,i,j,v in tr:
        if (v<=0)==ok[i//win]: W[h][i:j]=0
    x=account(M,dict(wb=W.mean(0),wg=m['wg']));return S(x['2020':],tb['2020':]),S(x,tb)
t=time.time();R['oracle_perfect']=rd(1.,np.random.default_rng(1));O={}
for q in(.5,.55,.6,.65,.7,.75,.8,.9):
    v=[rd(q,np.random.default_rng([int(100*q),s])) for s in range(60)];b0,b1=S(r['2020':],tb['2020':]),S(r,tb)
    O[q]={n:dict(cagr=round(float(np.median([x[i]['cagr'] for x in v])),1),sharpe=round(float(np.median([x[i]['sharpe'] for x in v])),2),fall=round(float(np.median([x[i]['fall'] for x in v])),1),beat_raw=round(float(np.mean([x[i]['cagr']>b['cagr'] for x in v])),2),beat_risk=round(float(np.mean([x[i]['sharpe']>b['sharpe'] for x in v])),2)) for i,(n,b) in enumerate((('2020on',b0),('all',b1)))}
R['mint']=[b0,b1];R['oracle']=O;print('t',round(time.time()-t))
# F1
P={};P['btc']=2*(full.btc+full.btc_cost+full.funding)-tb;P['gold']=2*(full.gold+full.gold_cost)-full.wg*tb
e=pd.read_csv(f"{dd.RAW}/mind/etf22.csv",index_col=0,parse_dates=True);e=e[e.index<'2025-07-01'];Y={};H={}
for k in e: 
    z=e[k].dropna();sg,sz=panel_base(z.values,252,'fund');hh=_book(z.values,np.nan_to_num(sg*sz),.2,.85,.15,.5);held=pd.Series(np.r_[0,0,hh[:-2]],z.index);H[k]=held.reindex(r.index,method='ffill').fillna(0)
    Y[k]=pd.Series(panel_ret(z.values,sg*sz,'fund'),z.index).reindex(r.index).fillna(0)-H[k]*tb
oth=[k for k in e if k not in('GLD','SPY','IEF','TLT')];P['shares']=Y['SPY'];P['bond']=(Y['IEF']+Y['TLT'])/2;P['mix']=pd.DataFrame(Y)[oth].mean(axis=1);use=pd.DataFrame(dict(btc=1.,gold=full.wg,shares=H['SPY'],bond=(H['IEF']+H['TLT'])/2,mix=pd.DataFrame(H)[oth].mean(axis=1),inc=1.),index=r.index)
def f1(inc,spread=0.):
    X=pd.DataFrame(P|dict(inc=(inc-tb)['2020':]));ex=r-tb;out=[];mon=[]
    for y in range(2019,2026):
        Q=X[:str(y-1)];Q=Q[[c for c in Q if Q[c].count()>=330]];s=Q.mean()/Q.std()*365**.5;q=(.5*s+.5*s.mean()).clip(0,2);w=q/Q.std();w*=ex[:str(y-1)].std()/(Q.fillna(0)*w).sum(axis=1).std()
        if 'inc' in w: w['inc']=min(w['inc'],.4)
        u=(use.loc[str(y),w.index]*w).sum(axis=1);mon.append(u);out.append((X.loc[str(y),w.index].fillna(0)*w).sum(axis=1)-(u-1).clip(lower=0)*spread/365)
    n=pd.concat(out);u=pd.concat(mon);b=ex[n.index];d=n*b.std()/n.std()-b;return dict(gain=round(float(100*365*d.mean()),2),se=round(float(blk(d)),2),money_used_avg=round(float(u.mean()),2),money_used_max=round(float(u.max()),2),share_days_borrowing=round(float((u>1).mean()),2))
R['F1']=f1(I.theirs);R['F1_borrow_1.5pct']=f1(I.theirs,.015);R['F1_fixed_income']=f1(I.fixed_cost,.015)
json.dump(R,open('front.json','w'),default=float,indent=1);[print(k,json.dumps(v,default=float)) for k,v in R.items()]
