"""E1. How many independent markets are there to learn from? Descriptive only: no profit is computed or printed.
All rows on or after 2025-07-01 are dropped at load."""
import glob, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
R='/home/user/solve/raw/refine/e8/raw/'; OUT='/home/user/solve/out/'; CUT=pd.Timestamp('2025-07-01')
rng=np.random.default_rng(20261228)
def cut(d):
    d.index=pd.to_datetime(d.index); return d[d.index<CUT].sort_index()
coins=cut(pd.read_parquet(R+'trend/coins_daily.parquet'))
b={}
for f in glob.glob(R+'b1/*.csv'):
    s=pd.read_csv(f,index_col=0)['adj']; b[os.path.basename(f)[:-4]]=cut(s.to_frame())['adj']
b1=pd.DataFrame(b)
y=pd.read_parquet(R+'tech1/yahoo.parquet',columns=['date','adj','m','kind']); y['date']=pd.to_datetime(y.date); y=y[y.date<CUT]
kind=y.groupby('m').kind.first(); yw=y.pivot_table(index='date',columns='m',values='adj')
etf=cut(pd.read_csv(R+'mind/etf22.csv',index_col=0))
FUT=['6AF','6BF','6EF','6JF','CLF','CTF','GCF','HGF','HOF','KCF','LEF','NGF','SBF','SIF','ZBF','ZNF','ZCF','ZSF','ZWF','ESF','NQF','AXJO','FTSE','GDAXI','HSI','N225']
yw=yw.drop(columns=[c for c in ['^VIX','^IRX'] if c in yw])
def weekly(p,n=1):
    p=p.where(p>0).ffill(limit=5).resample('W-WED').last()
    r=np.log(p).diff(n)
    if n>1: r=r.iloc[::n]
    return r.replace([np.inf,-np.inf],np.nan)
def clean(w,start,cov=.95):
    w=w[(w.index>=start)&(w.index<CUT)]
    w=w.loc[:,w.notna().mean()>=cov]; w=w.loc[:,w.std()>1e-5]
    lim=8*w.apply(lambda s:(s-s.median()).abs().median()*1.4826)   # tame contract rolls/data errors
    return w.clip(-lim,lim,axis=1).dropna(how='all').fillna(0)
def corr(x,center=True):
    x=np.asarray(x,float)
    if center: x=x-x.mean(0)
    x=x/np.sqrt((x**2).mean(0)); return x.T@x/len(x)
def measures(C,T):
    n=len(C); o=C[~np.eye(n,dtype=bool)]
    s2=max((o**2-(1-o**2)**2/T).sum(),0)      # remove sampling noise in squared links
    pr=n*n/(n+s2); raw=n*n/(C**2).sum()
    va=n*n/C.sum()
    return pr,raw,va,o.mean(),np.sqrt(s2/len(o))
rows=[]
def add(group,what,x,center=True,note=''):
    C=corr(x,center); T=len(x); pr,raw,va,m,rms=measures(C,T)
    rows.append(dict(group=group,view=what,markets=x.shape[1],weeks=T,eff_learning_PR=round(pr,1),PR_uncorrected=round(raw,1),
        eff_long_only_VAR=round(va,1),mean_link=round(m,3),rms_link=round(rms,3),note=note)); return pr
def resid_oos(w,k,look=156,step=26):
    """remove k factors whose loadings come only from the previous 3 years"""
    X=w.values; out=[]
    for s in range(look,len(X),step):
        tr=X[s-look:s]; mu,sd=tr.mean(0),tr.std(0)+1e-9; Z=(tr-mu)/sd
        V=np.linalg.svd(Z,full_matrices=False)[2][:k].T
        te=(X[s:s+step]-mu)/sd; out.append(te-te@V@V.T)
    return pd.DataFrame(np.vstack(out),index=w.index[look:look+sum(map(len,out))],columns=w.columns)
def resid_in(w,k):
    Z=(w-w.mean())/w.std(); V=np.linalg.svd(Z.values,full_matrices=False)[2][:k].T
    return Z-(Z.values@V@V.T)
def ruleexp(w):
    """sign of past ~30 days (4 weeks) times next week's scaled move; ONLY its links are used"""
    sg=np.sign(w.rolling(4).sum()).shift(1); vol=w.rolling(26,min_periods=13).std().shift(1)
    return (sg*w/vol).iloc[27:].replace([np.inf,-np.inf],np.nan).fillna(0).clip(-8,8)
def regimes(g,w):
    ix=((w-w.mean())/w.std()).mean(axis=1); q=ix.quantile(.1); bad=ix<=q; mid=(ix>ix.quantile(.25))&(ix<ix.quantile(.75))
    Z=(w-w.mean())/w.std()
    add(g,'calm weeks (middle half of index)',Z[mid]); add(g,'panic weeks (worst 10%)',Z[bad],note='centred in panic weeks; selection flatters')
    p=add(g,'panic weeks, moves from normal mean',Z[bad],center=False,note='falling together counted')
    # what the same rule shows in an ordinary bell-curve world with the same links
    L=np.linalg.cholesky(corr(Z)*.999+np.eye(Z.shape[1])*.001); G=rng.standard_normal((len(Z)*20,Z.shape[1]))@L.T
    i=G.mean(1); sel=G[i<=np.quantile(i,.1)]; add(g,'bell-curve benchmark for panic row',sel,center=False,note='x20 draws')
    v=ix.rolling(4).std().shift(1); hv=v>=v.quantile(.9)
    add(g,'stormy weeks (index swing of prior 4 weeks in top 10%)',Z[hv.values]); add(g,'quiet weeks (prior swing below middle)',Z[(v<v.median()).values])
def full(g,w,ks=(1,3,5),look=156):
    base=add(g,'all weeks, raw moves',w)
    add(g,'trend-style exposure (links only)',ruleexp(w))
    for k in ks:
        if w.shape[1]>k+4: add(g,f'neutral after {k} factors (same-period)',resid_in(w,k))
    for k in ks:
        if w.shape[1]>k+4 and len(w)>look+60: 
            r=resid_oos(w,k,look); add(g,f'neutral after {k} factors (hedge from earlier years)',r)
            if k==3: add(g,'trend-style on neutral moves (links only)',ruleexp(r)); regimes(g+' | neutral 3',r)
    regimes(g,w)
fut=b1[FUT]
ywx=yw.copy()
allp=pd.concat({'c':coins,'f':fut,'y':ywx,'e':etf},axis=1); 
allp.columns=[f'{a}:{m}' for a,m in allp.columns]
# drop the same instrument under two names
drop=[]; ynames=set(yw.columns)
norm={'6AF':'6A=F','6BF':'6B=F','6EF':'6E=F','6JF':'6J=F','CLF':'CL=F','CTF':'CT=F','GCF':'GC=F','HGF':'HG=F','HOF':'HO=F','KCF':'KC=F','LEF':'LE=F','NGF':'NG=F','SBF':'SB=F','SIF':'SI=F','ZBF':'ZB=F','ZNF':'ZN=F','ZCF':'ZC=F','ZSF':'ZS=F','ZWF':'ZW=F','AXJO':'^AXJO','FTSE':'^FTSE','GDAXI':'^GDAXI','HSI':'^HSI','N225':'^N225'}
drop+=[f'f:{k}' for k,v in norm.items() if v in ynames]+[f'e:{m}' for m in etf if m in ynames]
allp=allp.drop(columns=drop)
W=dict(c10=clean(weekly(coins),'2022-01-05'),
 fut=clean(weekly(fut),'2010-01-01'), wide=clean(weekly(ywx),'2010-01-01'),
 noshare=clean(weekly(ywx[[c for c in ywx if kind[c]!='share']]),'2010-01-01'),
 share=clean(weekly(ywx[[c for c in ywx if kind[c]=='share']]),'2010-01-01'),
 allin=clean(weekly(allp),'2022-01-05'))
names=dict(c10='coins (10, without Bitcoin), 2022-25H1',fut='futures, FX, indexes (26), 2010-25H1',wide='wide Yahoo set, 2010-25H1',noshare='wide set without single shares, 2010-25H1',share='US shares only, 2010-25H1',allin='everything together, 2022-25H1')
for k in W: 
    full(names[k],W[k],ks=(1,3) if k=='c10' else (1,3,5,10),look=104 if k in('allin','c10') else 156)
for k in ('fut','wide','noshare'):   # same recent window as coins
    add(names[k],'all weeks, 2022-25H1 only',W[k][W[k].index>='2022-01-05'])
P2=dict(c10=(coins,'2022-01-05'),fut=(fut,'2010-01-01'),wide=(ywx,'2010-01-01'),allin=(allp,'2022-01-05'))
for k,(p,s) in P2.items(): add(names[k],'two-week moves (clock check)',clean(weekly(p,2),s))
# best weighting instead of equal weight: weights from first half, judged on second half
def gls(g,x):
    h=len(x)//2; A,B=x[:h],x[h:]; Ca=corr(A)**2; n=len(Ca); 
    best=None
    for lam in (.05,.2,.5):
        w=np.linalg.solve(Ca*(1-lam)+np.eye(n)*lam,np.ones(n)); w=np.clip(w,0,None)
        Cb=corr(B); S=Cb**2-(1-Cb**2)**2/len(B); np.fill_diagonal(S,1); e=w.sum()**2/(w@S@w)
        rows.append(dict(group=g,view=f'best weights from first half, judged on second (shrink {lam})',markets=n,weeks=len(B),eff_learning_PR=round(e,1)))
for k in ('fut','wide','noshare','allin'): gls(names[k],W[k]); 
for k in ('wide','noshare'): gls(names[k]+' | neutral 3',resid_oos(W[k],3))
d=pd.DataFrame(rows); d['learning_cases_a_year']=(d.eff_learning_PR*52).round(0); d.to_csv(OUT+'adaptive_e1.csv',index=False)
# stability by 3-year block
st=[]
for k in ('fut','wide','noshare'):
    for s in range(2010,2025,3):
        x=W[k][(W[k].index.year>=s)&(W[k].index.year<s+3)]; pr,_,va,m,_r=measures(corr(x),len(x)); st.append(dict(group=names[k],start=s,weeks=len(x),eff_learning_PR=round(pr,1),eff_long_only_VAR=round(va,1)))
pd.DataFrame(st).to_csv(OUT+'adaptive_e1_blocks.csv',index=False)
# estimator check: truly independent noise must give N
chk=[]
for n,t in ((10,180),(26,800),(420,800),(430,180),(420,80)):
    x=rng.standard_normal((t,n)); pr,raw,va,_,_=measures(corr(x),t); chk.append((n,t,round(pr),round(raw),round(va)))
print('check noise (N,T,PR,uncorrected,VAR)',chk)
pd.set_option('display.width',220,'display.max_rows',400,'display.max_colwidth',62); print(d.drop(columns=['note','PR_uncorrected']).to_string()); print(pd.DataFrame(st).to_string())
# The number that matters when ONE rule is judged across many markets: 1 / variance of the average of the rule's scaled outcomes.
ex=[]
def effmean(x):  # x: weeks x markets, scaled outcomes; centred, so no profit is shown
    z=np.asarray(x,float); z=(z-z.mean(0))/z.std(0); return 1/z.mean(1).var()
def boot(x,B=400,L=8):
    z=np.asarray(x,float); z=(z-z.mean(0))/z.std(0); a=z.mean(1); T=len(a); o=[]
    for _ in range(B):
        i=(rng.integers(0,T,T//L+1)[:,None]+np.arange(L)).ravel()[:T]%T; o.append(1/a[i].var())
    return np.percentile(o,[5,95])
for k in W:
    w=W[k]; look=104 if k in('allin','c10') else 156
    views={'raw':w}
    for f in ((1,3) if k=='c10' else (1,3,10)): views[f'neutral {f}, earlier hedge']=resid_oos(w,f,look)
    for v,x in views.items():
        sc=(x/x.rolling(26,min_periods=13).std().shift(1)).clip(-8,8)
        zz=(w-w.mean())/w.std(); ix=zz.mean(axis=1)
        for rule,sg in {'trend 4 weeks':np.sign(x.rolling(4).sum()).shift(1),'relative trend (rank within set)':(x.rolling(4).sum().rank(axis=1,pct=True)-.5).shift(1),'unrelated random clue':pd.DataFrame(rng.choice([-1.,1.],x.shape),index=x.index,columns=x.columns)}.items():
            e=(sg*sc).iloc[27:].replace([np.inf,-np.inf],np.nan).fillna(0); e=e.loc[:,e.std()>0]
            i=ix.reindex(e.index); pan=(i<=ix.quantile(.1)).values; cal=((i>ix.quantile(.25))&(i<ix.quantile(.75))).values
            lo,hi=boot(e); n=effmean(e)
            ex.append(dict(group=names[k],view=v,rule=rule,markets=e.shape[1],weeks=len(e),eff=round(n,1),lo=round(lo,1),hi=round(hi,1),calm=round(effmean(e[cal]),1),panic=round(effmean(e[pan]),1) if pan.sum()>15 else np.nan,years_link05=round(7.85/.0025/52/n,1),years_link02=round(7.85/.0004/52/n,1)))
ex=pd.DataFrame(ex); ex.to_csv(OUT+'adaptive_e1_rules.csv',index=False); print('RULES'); print(ex.to_string())
