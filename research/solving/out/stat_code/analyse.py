import pandas as pd,numpy as np,itertools,json
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from prep import P
OUT='/home/user/solve/out/'; rng=np.random.default_rng(1)
S={'GOLD':dict(start='2007-02-13',dr=['dollar','real10','infl10','y2','shares','fear_vix','credit','oil','epu','yuan','netliq','gvz']),
   'BTC':dict(start='2020-01-02',dr=['shares_nq','fear_vix','dollar','real10','infl10','y2','GOLD','funding','stable','netflow_cum','addr','netliq'])}
LATE={'stable','netflow_cum','addr','epu','credit'}   # value complete/published after the 16:00 close: skip one extra day
def subsetR2(C,p):
    """C corr matrix with y last -> R2 for every subset bitmask"""
    R=np.zeros(1<<p)
    for k in range(1,p+1):
        idx=np.array(list(itertools.combinations(range(p),k)))
        A=C[idx[:,:,None],idx[:,None,:]]+1e-9*np.eye(k); b=C[idx,p]
        x=np.linalg.solve(A,b[...,None])[...,0]
        R[(1<<idx).sum(1)]=(x*b).sum(1)
    return R
from math import factorial as F
def lmg(Z):
    C=np.corrcoef(Z.T); p=C.shape[0]-1; R=subsetR2(C,p); m=np.arange(1<<p); sz=np.array([bin(i).count('1') for i in m])
    w=np.array([F(s)*F(p-s-1)/F(p) if s<p else 0 for s in range(p+1)])
    sh=np.empty(p); last=np.empty(p)
    for j in range(p):
        wo=m[(m>>j)&1==0]; sh[j]=(w[sz[wo]]*(R[wo|1<<j]-R[wo])).sum(); last[j]=R[-1]-R[-1^(1<<j)] if False else R[(1<<p)-1]-R[((1<<p)-1)^(1<<j)]
    return C[:p,p],sh,last,R[(1<<p)-1]
def boot(Z,B=400,bl=8):
    n=len(Z); o=[]
    for _ in range(B):
        s=rng.integers(0,n,int(np.ceil(n/bl))); i=((s[:,None]+np.arange(bl))%n).ravel()[:n]; o.append(lmg(Z[i]))
    return [np.array([x[k] for x in o]) for k in range(4)]
def hac(y,x,l):
    d=pd.concat([y,x],axis=1).replace([np.inf,-np.inf],np.nan).dropna(); Y=(d.iloc[:,0]-d.iloc[:,0].mean())/d.iloc[:,0].std(); X=(d.iloc[:,1]-d.iloc[:,1].mean())/d.iloc[:,1].std()
    r=sm.OLS(Y,sm.add_constant(X)).fit(cov_type='HAC',cov_kwds=dict(maxlags=l,use_correction=True)); return r.params.iloc[1],r.bse.iloc[1],r.pvalues.iloc[1],len(d)
wins=lambda s:s.clip(*s.quantile([.005,.995]))
res={};alltests=[];summ={}
for a,c in S.items():
    Q=P.loc[c['start']:,[a]+c['dr']].copy(); Q=Q.ffill(limit=2)
    D=Q.diff(); W=Q.resample('W-WED').last().diff(); M=Q.resample('ME').last().diff()
    rows=[]
    zW=W[c['dr']+[a]].dropna(); cW,shW,laW,RW=lmg(zW.values); bC,bS,bL,bR=boot(zW.values)
    dd=[x for x in c['dr'] if x!='netliq']; zD=D[dd+[a]].dropna(); cD,shD,laD,RD=lmg(zD.values)
    zM=M[c['dr']+[a]].dropna(); cM,shM,laM,RM=lmg(zM.values)
    n,p=zW.shape[0],len(c['dr'])
    # leave-one-year-out honest R2
    yr=zW.index.year; e=0
    X=sm.add_constant(zW[c['dr']])
    for y_ in np.unique(yr):
        f=sm.OLS(zW[a][yr!=y_],X[yr!=y_]).fit(); e+=((zW[a][yr==y_]-f.predict(X[yr==y_]))**2).sum()
    cv=1-e/((zW[a]-zW[a].mean())**2).sum()
    adj=lambda R,n,p:1-(1-R)*(n-1)/(n-p-1)
    # allow yearly changing betas (adjusted)
    ssr=0;dfu=0
    for y_ in np.unique(yr):
        g=zD[zD.index.year==y_]; f=sm.OLS(g[a],sm.add_constant(g[dd])).fit(); ssr+=f.ssr; dfu+=f.df_resid
    tv=1-(ssr/dfu)/zD[a].var()
    summ[a]=dict(nD=len(zD),nW=n,nM=len(zM),R2_day=RD,R2_day_adj=adj(RD,len(zD),len(dd)),R2_day_yearly_betas_adj=tv,R2_week=RW,R2_week_adj=adj(RW,n,p),R2_week_lo=np.quantile(bR,.05),R2_week_hi=np.quantile(bR,.95),R2_week_leave_year_out=cv,R2_month=RM,R2_month_adj=adj(RM,len(zM),p),sd_day=zD[a].std()*100,sd_week=zW[a].std()*100,sd_month=zM[a].std()*100)
    fwd=lambda k,h:Q[a].shift(-k-h)-Q[a].shift(-k)
    for j,x in enumerate(c['dr']):
        k=2 if x=='netliq' else 1 if x in LATE else 0
        base=(W if x=='netliq' else D)
        # yearly betas
        yb=[];
        for y_,g in (W if x=='netliq' else D)[[a,x]].dropna().groupby(lambda i:i.year):
            if len(g)>=20: yb.append(g[a].cov(g[x])/g[x].var()*(base[x].std())*100)
        yb=np.array(yb); full=np.sign(cW[j]); same=(np.sign(yb)==full).mean()
        r=dict(asset=a,driver=x,years=len(yb))
        r['day_move_per_sd_%']=np.nan if x=='netliq' else cD[dd.index(x)]*zD[a].std()*100
        r['week_move_per_sd_%']=cW[j]*zW[a].std()*100; r['wk_lo']=np.quantile(bC[:,j],.05)*zW[a].std()*100; r['wk_hi']=np.quantile(bC[:,j],.95)*zW[a].std()*100
        r['month_move_per_sd_%']=cM[j]*zM[a].std()*100
        r['alone_R2_week_%']=cW[j]**2*100; r['LMG_day_%']=np.nan if x=='netliq' else shD[dd.index(x)]*100
        r['LMG_week_%']=shW[j]*100; r['LMG_lo']=np.quantile(bS[:,j],.05)*100; r['LMG_hi']=np.quantile(bS[:,j],.95)*100; r['added_last_week_%']=laW[j]*100; r['LMG_month_%']=shM[j]*100
        r['beta_year_min']=yb.min(); r['beta_year_max']=yb.max(); r['years_opposite_sign']=int((np.sign(yb)!=full).sum()); r['share_years_same_sign']=same
        ci=r['wk_lo']*r['wk_hi']>0
        r['grade']='A' if ci and same>=.9 and shW[j]>=.03 else 'B' if ci and same>=.75 else 'C' if ci or same>=.75 else 'D'
        cy,cs,cp,_=hac(W[a],W[x],4); r['same_week_link']=cy; r['same_week_se']=cs;r['same_week_p']=cp
        r['same_day_link']=np.nan if x=='netliq' else cD[dd.index(x)]
        if x=='netliq':
            x1=x5=Q[x].diff(5)[Q.index.dayofweek==2]
        else: x1,x5=Q[x].diff(),Q[x].diff(5)
        for nm,xx,h,l in(('next_day',x1,1,5),('next_5d',x5,5,10)):
            y=fwd(k,h).reindex(xx.index); b,s,pv,N=hac(y,xx,l if x!='netliq' else 2); r[nm+'_link'],r[nm+'_se'],r[nm+'_p']=b,s,pv; alltests.append((a,x,nm,b,s,pv,N))
        b,s,pv,N=hac(Q[x].shift(-5)-Q[x],Q[a].diff(5),10); r['price_leads_driver_5d'],r['price_leads_se'],r['price_leads_p']=b,s,pv
        rows.append(r)
    T=pd.DataFrame(rows).sort_values('LMG_week_%',ascending=False); res[a]=T
    # extra lag tests
    ex={'own_past_5d':Q[a].diff(5),'own_past_20d':P[a].diff(20).loc[c['start']:]}
    if a=='BTC': ex['funding_level']=Q.funding
    if a=='GOLD': ex['gdx_own_5d']=(P.miners.diff()-1.6*P.GOLD.diff()).rolling(5).sum().loc[c['start']:]; ex['vix_level']=Q.fear_vix
    for nm,xx in ex.items():
        for hn,h,l in(('next_day',1,5),('next_5d',5,10)): alltests.append((a,nm,hn,*hac(fwd(0,h),xx,l)))
    # joint forecast, expanding window, next week from this week (delayed drivers use 1-day-older values)
    Z=pd.DataFrame({x:(Q[x].shift(2 if x=='netliq' else 1 if x in LATE else 0)).diff(5) for x in c['dr']}); Z=(Z/Z.std()); Z['y']=fwd(0,5); Z=Z[Z.index.dayofweek==4].dropna()
    n0=104; num=den=0; pr=[];ac=[]
    for i in range(n0,len(Z)-1):
        tr=Z.iloc[:i-1]; f=sm.OLS(tr.y,sm.add_constant(tr[c['dr']])).fit(); q=float((Z.iloc[i][c['dr']]*f.params[1:]).sum()+f.params.iloc[0]); num+=(Z.y.iloc[i]-q)**2; den+=(Z.y.iloc[i]-tr.y.mean())**2; pr.append(q);ac.append(Z.y.iloc[i])
    fi=sm.OLS(Z.y,sm.add_constant(Z[c['dr']])).fit()
    summ[a].update(next_week_R2_insample=fi.rsquared,next_week_R2_insample_adj=fi.rsquared_adj,next_week_R2_out_of_sample=1-num/den,next_week_oos_link=np.corrcoef(pr,ac)[0,1],next_week_oos_n=len(pr))
TT=pd.DataFrame(alltests,columns='asset driver horizon link se p n'.split()); TT['holm_p']=multipletests(TT.p,method='holm')[1]
TT.to_csv(OUT+'lagged_link_tests.csv',index=False)
for a,T in res.items():
    for hn in('next_day','next_5d'): T[hn+'_holm']=[TT[(TT.asset==a)&(TT.driver==x)&(TT.horizon==hn)].holm_p.iloc[0] for x in T.driver]
rev=pd.concat(res.values()); rp=multipletests(np.r_[rev.price_leads_p],method='holm')[1]; i=0
for a in res: res[a]['price_leads_holm']=rp[i:i+len(res[a])]; i+=len(res[a]); res[a].to_csv(OUT+f'drivers_{a.lower()}.csv',index=False)
pd.DataFrame(summ).to_csv(OUT+'driver_summary.csv')
if __name__=='__main__':
    pd.set_option('display.width',260,'display.max_columns',60)
    for a,T in res.items():
        print(a); print(T.iloc[:,1:21].round(2).to_string()); print(T[['driver','same_day_link','same_week_link','same_week_p','next_day_link','next_day_se','next_day_p','next_day_holm','next_5d_link','next_5d_se','next_5d_p','next_5d_holm','price_leads_driver_5d','price_leads_holm']].round(3).to_string())
    print(pd.DataFrame(summ).round(3)); print(len(TT)); print(TT.sort_values('p').head(8).round(4)); print(TT.tail(20).round(3))
