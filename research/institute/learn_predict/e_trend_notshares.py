"""E2/E3: pooled learning of trend deterioration and favourable moments"""
sys_=__import__('sys'); sys_.path.insert(0,'/home/user/mint/research/institute/learn_predict'); from lib import *; import time,pickle; T0=time.time(); NF=['agree','age','strength','fading','swing rising','under high']
def feats(p):
    p=np.asarray(p,float); n=len(p); r=np.r_[0,p[1:]/p[:-1]-1]; v=np.sqrt(ew(r*r,20)); vf=np.sqrt(ew(r*r,4)); vl=np.sqrt(ew(r*r,125)); Z=np.zeros((5,n)); 
    for j,L in enumerate(L5): Z[j,L:]=(p[L:]/p[:-L]-1)/np.maximum(v[L:]*L**.5,1e-9)
    ag=(Z>0).mean(0); st=np.clip(Z,-4,4).mean(0); fa=st-np.r_[np.zeros(10),st[:-10]]; on=ag>0; age=np.zeros(n); hi=np.zeros(n)
    for i in range(1,n): age[i]=age[i-1]+1 if on[i] else 0; hi[i]=max(hi[i-1],p[i]) if age[i]>1 else p[i]
    X=np.c_[ag-.8,np.log1p(age)/1.2-2.4,st-1.,fa,np.log(vf/np.maximum(vl,1e-9)),np.clip((hi/p-1)/np.maximum(v,1e-9),0,10)/2-1]; Y=[]
    for h in(5,20): y=np.full(n,np.nan); y[:n-h]=(p[h:]/p[:-h]-1)/np.maximum(v[:n-h]*h**.5,1e-9); Y.append(np.clip(y,-5,5))
    ok=on&(np.arange(n)>250)&(v>1e-5)&np.isfinite(X).all(1); return X,np.array(Y).T,ok
def expand(X):
    X=np.clip(X,-3,3); q=[X]+[X[:,[i]]*X[:,i:] for i in range(X.shape[1])]; return np.concatenate(q,1)
def load():
    d=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); d=d[(d.date<='2025-06-30')&(d.adj>0)]; O={}
    for m,g in d.groupby('m',sort=True):
        if m in('^IRX','^VIX','GC=F','GLD'): continue
        s=pd.Series(g.adj.values,pd.DatetimeIndex(g.date.values)); s=s[~s.index.duplicated()]; a=s.pct_change().abs(); s=s[~(a>1.5)]; O[m]=(g.kind.iloc[0],s)
    C=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')
    for k in C: O[k]=('coin',C[k].dropna())
    return O
def bl(a,b,L=60,B=600,seed=4):
    """link, block error"""
    n=len(a); c=np.corrcoef(a,b)[0,1]; ix=eng.cb(n,B,L=L,seed=seed); return c,np.std([np.corrcoef(a[i],b[i])[0,1] for i in ix])
if __name__=='__main__':
    mk=load(); names=list(mk); g=np.random.default_rng(47001); unseen={m for m in names if mk[m][0]!='coin' and g.random()<1/3}; M=world(); P=pd.Series(M.p[::24][1:],RD); gd=M.g[M.g.index<='2025-06-30']; T={'Bitcoin':P,'gold':gd}
    XX=[];YY=[];DDt=[];MM=[]; F={}
    for m in names+list(T):
        s=T[m] if m in T else mk[m][1]; X,Y,ok=feats(s.values); day=(s.index-pd.Timestamp('1980-01-01')).days.values; F[m]=(expand(X),Y,ok,day)
        if m in T or m in unseen or mk[m][0]=='share': continue
        k=ok; XX.append(F[m][0][k].astype(np.float32)); YY.append(Y[k].astype(np.float32)); DDt.append(day[k]); MM.append(np.full(k.sum(),names.index(m),np.int16))
    XX=np.concatenate(XX); YY=np.concatenate(YY); DDt=np.concatenate(DDt); MM=np.concatenate(MM); print('rows',XX.shape,'markets',len(names),'unseen',len(unseen),time.time()-T0,flush=True)
    cnt=np.bincount(DDt,minlength=20000); W=1/cnt[DDt]; coin=np.isin(MM,[i for i,m in enumerate(names) if mk[m][0]=='coin']); K=XX.shape[1]; J=lambda y:(pd.Timestamp(f'{y}-01-01')-pd.Timestamp('1980-01-01')).days
    pred={m:np.full((len(F[m][3]),2,3),np.nan) for m in F}; pc={m:np.full((len(F[m][3]),2,3),np.nan) for m in F}; own={m:np.full((len(F[m][3]),2),np.nan) for m in T}; coef=[]
    def tgt(y): return np.c_[y,(y<-1)*1.,(y>1)*1.]
    # yearly sufficient statistics
    yrs=list(range(1986,2026)); 
    def stat(h,sel,w,a,b):
        i=sel&(DDt>=a)&(DDt<b)&np.isfinite(YY[:,h]); A=np.c_[np.ones(i.sum()),XX[i]].astype(float); y=tgt(YY[i,h].astype(float)); q=w[i][:,None]; return A.T@(A*q),A.T@(y*q)
    lams=(300,3000,30000)
    def solve(A,B,l): D=np.diag(np.r_[0,np.full(K,float(l))]); return np.linalg.solve(A+D+1e-6*np.eye(K+1),B)
    for h,H in enumerate((5,20)):
        cal=int(H*1.5)+3; S={y:stat(h,np.ones(len(W),bool),W,J(y),J(y+1)-cal) for y in yrs}; Wc=np.where(coin,W,0); 
        for y in range(2000,2026):
            tr=[z for z in yrs if z<y]; A=sum(S[z][0] for z in tr); B=sum(S[z][1] for z in tr); va=tr[-5:]; Av=sum(S[z][0] for z in va); Bv=sum(S[z][1] for z in va); A0,B0=A-Av,B-Bv
            sc=[]
            for l in lams: b=solve(A0,B0,l)[:,0]; sc.append(b@Av@b-2*b@Bv[:,0])
            l=lams[int(np.argmin(sc))]; b=solve(A,B,l); coef.append(dict(h=H,year=y,lam=l)|dict(zip(NF,b[1:7,0])))
            for m,(X,Y,ok,day) in F.items():
                j=(day>=J(y))&(day<J(y+1)); pred[m][j,h]=np.c_[np.ones(j.sum()),X[j]]@b
                if m in T and y>=2008 and j.any():                                # own deviation shrunk to the pool: ridge on what the pool misses; weight of the pool = 1000 days' rows
                    i=ok&(day<J(y)-cal)&np.isfinite(Y[:,h])
                    if i.sum()>200: Xo=np.c_[np.ones(i.sum()),X[i][:,:6]]; dlt=np.linalg.solve(Xo.T@Xo+np.eye(7)*1000,Xo.T@(Y[i,h]-np.c_[np.ones(i.sum()),X[i]]@b[:,0])); own[m][j,h]=pred[m][j,h,0]+np.c_[np.ones(j.sum()),X[j][:,:6]]@dlt
            if y>=2021:
                i=coin&(DDt<J(y)-cal)&np.isfinite(YY[:,h]); 
                if i.sum()>500: A=np.c_[np.ones(i.sum()),XX[i]].astype(float); q=W[i][:,None]*0+1/10; bb=np.linalg.solve(A.T@(A*q)+np.eye(K+1)*30,A.T@((tgt(YY[i,h].astype(float))-A@b)*q)); j=(F['Bitcoin'][3]>=J(y))&(F['Bitcoin'][3]<J(y+1)); pc['Bitcoin'][j,h]=np.c_[np.ones(j.sum()),F['Bitcoin'][0][j]]@(b+bb)
    pickle.dump({m:(pred[m],F[m][3],own[m],pc[m]) for m in T},open('/tmp/lpwork/pred_ns.pkl','wb')); R=[]
    def rep(nm,pr,y,ok,day,a,h,H):
        i=ok&(day>=J(a))&np.isfinite(y)&np.isfinite(pr[:,0]); t=tgt(y[i]); o=dict(test=nm,h=H,n=i.sum())
        for k,q in enumerate(('direction','bad','good')): c,e=bl(pr[i,k],t[:,k]); o[q]=c; o[q+'_e']=e
        o['bad to up']=np.corrcoef(pr[i,1],t[:,0])[0,1]; top=pr[i,1]>=np.quantile(pr[i,1],.8); o['bad% worst fifth']=100*t[top,1].mean(); o['bad% all']=100*t[:,1].mean(); gt=pr[i,2]>=np.quantile(pr[i,2],.8); o['good% best fifth']=100*t[gt,2].mean(); o['good% all']=100*t[:,2].mean(); R.append(o)
    for h,H in enumerate((5,20)):
        for m,a in(('Bitcoin',2016),('Bitcoin',2020),('gold',2006),('gold',2015)): X,Y,ok,day=F[m]; rep(f'{m} {a}',pred[m][:,h],Y[:,h],ok,day,a,h,H); q=np.repeat(own[m][:,[h]],3,1); rep(f'{m} {a} own part',q*np.array([1,-1,1]),Y[:,h],ok,day,a,h,H)
        X,Y,ok,day=F['Bitcoin']; rep('Bitcoin 2021 coins part',pc['Bitcoin'][:,h],Y[:,h],ok,day,2021,h,H)
        for nm,S in(('ten coins 2020',[m for m in names if mk[m][0]=='coin']),('unseen markets 2000',sorted(unseen)),('unseen, not shares',[m for m in sorted(unseen) if mk[m][0]!='share'])):
            for a in((2020,) if 'coins' in nm else (2000,2013)):
                D=[]; 
                for m in S: X,Y,ok,day=F[m]; i=ok&(day>=J(a))&np.isfinite(Y[:,h])&np.isfinite(pred[m][:,h,0]); t=tgt(Y[i,h]); D.append(pd.DataFrame(np.c_[day[i],pred[m][i,h],t]))
                D=pd.concat(D); L=[]; o=dict(test=f'{nm[:14]} {a}'+(' ns' if 'not' in nm else ''),h=H,n=len(D))
                for k,q in enumerate(('direction','bad','good')):
                    xy=(D[1+k]-D[1+k].mean())*(D[4+k]-D[4+k].mean())/(D[1+k].std()*D[4+k].std()); s=xy.groupby(D[0]).agg(['sum','count']); o[q]=s['sum'].sum()/s['count'].sum(); u=(s['sum']-o[q]*s['count']).values; o[q+'_e']=cbse(u)*len(u)/s['count'].sum()
                o['bad% worst fifth']=100*D[5][D[2]>=D[2].quantile(.8)].mean(); o['bad% all']=100*D[5].mean(); o['good% best fifth']=100*D[6][D[3]>=D[3].quantile(.8)].mean(); o['good% all']=100*D[6].mean(); R.append(o)
    R=pd.DataFrame(R); pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',400); print(R.round(3).to_string()); R.round(4).to_csv('out/trend_links_notshares.csv',index=False); co=pd.DataFrame(coef); co.round(4).to_csv('out/trend_coef_notshares.csv',index=False); print(co[co.year.isin([2005,2015,2020,2025])].round(3).to_string())
    # money
    r0,l,e,c=base(M); w0=c[kb()][0]; out=[]
    for h,H in enumerate((5,20)):
        for k,sg,nm in((0,1,'direction'),(1,-1,'bad'),(2,1,'good')):
            p=pd.Series(pred['Bitcoin'][:,h,k],RD); X,Y,ok,day=F['Bitcoin']; p[~ok]=np.nan; z=(p-p.expanding(60).mean())/p.expanding(60).std(); f=np.clip(1+.25*sg*z.fillna(0),.5,1.5).values; f=np.r_[1,f[:-1]]; w=np.minimum(w0*np.repeat(f,4)[:len(w0)],.85); out+=judge(with_btc(M,c,w)[0],r0,M.ir,f'{nm} {H}')
    O=pd.DataFrame(out); print(O.round(2).to_string()); O.round(3).to_csv('out/trend_money_notshares.csv',index=False); print(time.time()-T0)
