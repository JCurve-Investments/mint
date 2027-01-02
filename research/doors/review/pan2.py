"""Own rebuild of the panel (rules from the panel's PLAN.md; I had seen their program text by then, code is mine). Twins: (A) one common rotation of the size multipliers along days in position, (B) separate 126-day blocks shuffled inside each market. Errors: whole years drawn for all markets together."""
import sys,pickle; sys.dont_write_bytecode=True
import numpy as np,pandas as pd; from numba import njit
E='2025-06-30'; T=pd.to_numeric(pd.read_csv('/tmp/core/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()[:E]/100
RT=dict(CAD='IR3TIB01CAM156N',CHF='IR3TIB01CHM156N',INR='IRSTCI01INM156N',KRW='IR3TIB01KRM156N',MXN='IR3TIB01MXM156N',NOK='IR3TIB01NOM156N',SEK='IR3TIB01SEM156N',ZAR='IR3TIB01ZAM156N',NZD='IR3TIB01NZM156N',JPY='IR3TIB01JPM156N',EUR='IR3TIB01EZM156N',GBP='IR3TIB01GBM156N',USD='IR3TIB01USM156N',AUD='IR3TIB01AUM156N')
def rt(c): s=pd.to_numeric(pd.read_csv(f'/tmp/core/income/fred_{RT[c]}.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100; s.index+=pd.DateOffset(months=2); return s[:E]
def load():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj','kind']); y['date']=pd.to_datetime(y.date); y=y[y.date<=E]; O=[]
    for m,g in y.groupby('m',observed=True):
        if m in('^VIX','^IRX','GC=F','GLD','DX-Y.NYB','GDXJ'): continue
        fut=m.endswith('=F'); fx=m.endswith('=X'); s=(g.c if fut or fx or m[0]=='^' else g.adj.where(g.adj>0,g.c)); s=pd.Series(s.values.astype(float),pd.DatetimeIndex(g.date.values)).sort_index(); s=s[(s>0)]; s=s[~s.index.duplicated()]
        if len(s)<1512: continue
        r=s.pct_change().fillna(0)
        if fx or m[:2] in('6A','6B','6C','6E','6J','6M','6N','6S'): r=r.where(r.abs()<.2,0)
        gp=pd.Series(s.index,s.index).diff().dt.days.fillna(1); t=T.reindex(s.index,method='ffill').shift(1).fillna(.05)
        if fut: ex=r
        elif fx:
            if m[:3] not in RT or m[3:6] not in RT: continue
            a,b=[rt(z).reindex(s.index,method='ffill') for z in(m[:3],m[3:6])]; ex=r+(a-b).fillna(0)*gp/365
        else: ex=r-t*gp/365+(.025*gp/365 if m[0]=='^' else 0)
        low=fx or m[:2] in('ZT','ZF','ZN','ZB','6A','6B','6C','6E','6J','6M','6N','6S')
        O.append((m,'share' if g.kind.iloc[0]=='share' else 'futfx' if fut or fx else 'fund',252.,s.index,r.values,ex.values,.0002 if low else .0005))
    c=pd.read_parquet('/tmp/core/income/coins.parquet',columns=['s','date','c']); c['date']=pd.to_datetime(c.date); c=c[c.date<=E]; import re
    for m,g in c.groupby('s'):
        if m=='BTCUSDT' or re.search('UPUSDT|DOWNUSDT|BULL|BEAR|TUSD|USDC|USDP|FDUSD|BUSD|PAXG|XAUT|EUR|GBP|DAI|USDE|USTC|WBTC',m): continue
        s=g.set_index('date').c.sort_index(); s=s[~s.index.duplicated()].asfreq('D').ffill(); s=s[s>0].astype(float)
        if len(s)<500: continue
        r=s.pct_change().fillna(0)
        if r.abs().max()>4: continue
        O.append((m,'coin',365.,s.index,r.values,r.values-T.reindex(s.index,method='ffill').values/365,.001))
    return O
@njit(cache=True)
def hold(r,sig,w0,under,brk,band=.2):
    n=len(r); H=np.zeros(n); e=k=1.; h=0.; pb=pu=False
    for i in range(n):
        e*=1+h*r[i]; k=max(k,e); b=e<(1-brk)*k; u=under[i]; w=0.
        if sig[i]>0 and w0[i]==w0[i]: w=min(sig[i]*w0[i]*(.5 if b else 1.)*(.5 if u else 1.),.85)
        if w!=h and (abs(w-h)>band or w==0 or h==0 or b!=pb or u!=pu): h=w
        pb=b; pu=u; H[i]=h
    return H
def parts(r,ppy):
    p=np.cumprod(1+r); n=len(p); S=pd.Series; v=S(r*r).iloc[1:].ewm(halflife=20,adjust=False).mean().reindex(range(n)).values**.5; vy=np.fmax(v*ppy**.5,1e-4); tg=.7*S(vy).expanding(60).median().values; w0=np.minimum(tg/vy,1.); w0[~np.isfinite(tg)]=np.nan; flat=np.where(np.isfinite(tg),.7,np.nan); k=ppy/365; ma=S(p).rolling(int(200*k)).mean().values; und=np.where(np.isfinite(ma),p<ma,False); no=np.zeros(n,bool)
    def mom(L): y=np.zeros(n); y[L:]=(p[L:]/p[:-L]-1)/(np.fmax(v[L:],1e-5)*L**.5); return np.nan_to_num(y)
    Y=[mom(max(2,int(round(L*k)))) for L in(20,25,30,35,40)]; soft=lambda y:np.where(y>0,.5+.5*np.minimum(y,1),0.); hard=lambda y:(y>0)*1.
    B=lambda s=soft,w=w0,u=und,b=.15:np.mean([hold(r,s(y),w,u,b) for y in Y],0); av=lambda a:S(p).rolling(a).mean().values; G=lambda a,b:hold(r,(av(a)>av(b))*1.,w0,no,.15)
    e=B(); g=[G(*q) for q in((35,140),(42,170),(50,200),(60,240),(70,280))]; return v,tg,dict(P1=(e,B(s=hard)),P2=(e,B(w=flat)),P3=(e,B(u=no)),P4=(e,B(b=9.)),S3=(np.mean(g,0),g[2]),S3n=(np.mean([g[1],g[2],g[3]],0),g[2]),S3o=(np.mean([g[0],g[1],g[3],g[4]],0),np.mean(g,0)))
rng=np.random.default_rng(5); FR=rng.uniform(0,1,40)
def one(q):
    m,fam,ppy,idx,r,ex,c=q; v,tg,P=parts(r,ppy); n=len(r); s0=int(ppy)+20; yr=idx.year.values-1985; ny=41; O={}
    lim=8*np.nan_to_num(v,nan=.02); nx=np.r_[ex[1:],0.]; u0=np.clip(nx,-lim,lim)/tg; n2=np.r_[ex[2:],0.,0.]; u2=np.clip(n2,-lim,lim)/tg; I=slice(s0,n-2); Yr=np.bincount(yr[I],minlength=ny)/ppy; f=10/ppy**.5; cs=(c/tg)[I]
    for k,(H,H0) in P.items():
        h,g=H[I],H0[I]; ix=np.flatnonzero(g>1e-9)
        if len(ix)<300 or h.std()==0: continue
        U=u0[I]; yy=yr[I]; nz=lambda x:np.bincount(yy,x,minlength=ny)/x.std()*f; d={}; tr=lambda x:np.abs(np.diff(x,prepend=0))*cs; a,b=h*U,g*U; d['a']=nz(a); d['b']=nz(b); d['n1']=nz(a-tr(h))-nz(b-tr(g)); d['n2']=nz(a-2*tr(h))-nz(b-2*tr(g)); V=u2[I]; d['late']=nz(h*V-tr(h))-nz(g*V-tr(g))
        if k[0]=='P':
            mu=h[ix]/g[ix]; K=len(ix); lo=int(min(260,.35*K)); A=np.zeros(ny); B=np.zeros(ny); R=[]; sp=np.cumsum((g>0)&~np.r_[False,g[:-1]>0])*(g>0); S0=np.bincount(sp,b)[1:]/b.std(); S1=np.bincount(sp,a)[1:]/a.std(); lose=S0<0; top=np.argsort(-S0)[:10]; L=[]
            for z in FR:
                j=(np.arange(K)+int(lo+z*(K-lo-30)))%K; x=np.zeros(len(g)); x[ix]=g[ix]*mu[j]; w=nz(x*U); A+=w/len(FR); R.append(w.sum()); t_=np.bincount(sp,x*U)[1:]/(x*U).std(); L.append((t_[lose].sum(),t_[top].sum()))
            bl=[np.arange(i,min(i+126,K)) for i in range(0,K,126)]
            for _ in range(40): j=np.concatenate([bl[i] for i in rng.permutation(len(bl))]); x=np.zeros(len(g)); x[ix]=g[ix]*mu[j]; B+=nz(x*U)/40
            d.update(rA=A,rB=B,RR=np.array(R),sp=np.array([S0[lose].sum(),S1[lose].sum(),np.mean([q[0] for q in L]),S0[top].sum(),S1[top].sum(),np.mean([q[1] for q in L])])*f)
        O[k]=d
    return m,fam,Yr,O
if __name__=='__main__':
    O=load(); print(pd.Series([o[1] for o in O]).value_counts().to_dict(),flush=True); R=[one(o) for o in O]; pickle.dump(R,open('/tmp/rv/pan2.pkl','wb')); FAM=('share','fund','futfx','coin'); g=np.random.default_rng(3); BT=g.integers(0,41,(4000,41))
    def est(k,f,F=FAM,a=0,b=41):
        t=[];q=[]
        for fm in F:
            Z=[(f(r[3][k]),r[2]) for r in R if r[1]==fm and k in r[3]]; D=np.sum([z[0] for z in Z],0)[a:b]; Y=np.sum([z[1] for z in Z],0)[a:b]; t.append(D.sum()/Y.sum()); e=(D-t[-1]*Y)/Y.sum(); q.append(e)
        i=np.mean(q,0); nz=(i!=0).sum(); return np.mean(t),(i@i*nz/(nz-1))**.5,t,[(e@e)**.5 for e in q]
    s=lambda e:'%+.3f (%.3f)'%e[:2]; fm=lambda e:' '.join('%+.2f(%.2f)'%z for z in zip(*e[2:]))
    for k in('P1','P2','P3','P4'):
        a=est(k,lambda d:d['a']-d['rA']); dr=np.std(np.mean([np.sum([r[3][k]['RR'] for r in R if r[1]==x and k in r[3]],0)/sum(r[2].sum() for r in R if r[1]==x and k in r[3]) for x in FAM],0)); print(k,'skill A',s(a),'draw spread %.3f'%dr,'| skill B',s(est(k,lambda d:d['a']-d['rB'])),'| gross',s(est(k,lambda d:d['a']-d['b'])),'net',s(est(k,lambda d:d['n1'])),'double',s(est(k,lambda d:d['n2'])),'day late',s(est(k,lambda d:d['late'])),'| kinds skill',fm(a),'| net kinds',fm(est(k,lambda d:d['n1'])),'| no coins',s(est(k,lambda d:d['a']-d['rA'],FAM[:3])))
        Q=np.mean([np.sum([r[3][k]['sp'] for r in R if r[1]==x and k in r[3]],0)/sum(r[2].sum() for r in R if r[1]==x and k in r[3]) for x in FAM],0); print('    false rises saved %.1f%%, random %.1f%%; ten best kept %.0f%%, random %.0f%%'%(100*(1-Q[1]/Q[0]),100*(1-Q[2]/Q[0]),100*Q[4]/Q[3],100*Q[5]/Q[3]))
    for k in('S3','S3n','S3o'): a=est(k,lambda d:d['n1']); print(k,'net',s(a),'double',s(est(k,lambda d:d['n2'])),'day late',s(est(k,lambda d:d['late'])),'kinds',fm(a),'| no coins',s(est(k,lambda d:d['n1'],FAM[:3])),'| to 2012',s(est(k,lambda d:d['n1'],FAM[:3],0,28)),'2013 on',s(est(k,lambda d:d['n1'],FAM,28,41)))
    Z=[(r[3]['S3']['n1'],r[2]) for r in R if r[1]=='coin' and 'S3' in r[3]]; print('coins S3 by year 2018..',(np.sum([z[0] for z in Z],0)/np.maximum(np.sum([z[1] for z in Z],0),1e-9))[33:].round(2),'market-years',np.sum([z[1] for z in Z],0)[33:].round(0))
