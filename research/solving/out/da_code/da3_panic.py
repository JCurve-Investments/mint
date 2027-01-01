"""Rebuild of exp/: own weekly table, idle weeks, monthly, lead/lag, week end-day, power."""
from da_common import *
rng=np.random.default_rng(3);P='/mnt/project-files/'
def s(f,c=1):
    d=pd.read_csv(P+f);x=pd.Series(d.iloc[:,c].astype(float).values,index=pd.to_datetime(d.iloc[:,0]));return cut(x)
S={'MINT':s('final109/fund_momentum.csv',2),'share strength':s('final109/fund_momentum.csv',1)}
for n,f in{'carry':'track2_Q8-CARRY','index dips':'track2_INDEX-DIPS','bitcoin dips':'track2_BTC-DIPS','coin momentum':'track2_COIN-MOMENTUM','month end':'track2_V2-MONTHEND','breadth trend':'track2_BREADTH1','catastrophe':'track3_CATASTROPHE-SHRIX','mergers':'track3_MERGER-MERFX','floating notes':'track3_FLOATING-FLOT','funding gap':'track3_FG-XFUND_kc'}.items():S[n]=s(f'track3/{f}.csv')
spy=yf('SPY');h=btc_hour();b=h.copy();b.index=b.index.tz_localize(None);b=b.groupby((b.index-pd.Timedelta(minutes=1)).normalize()).last()
def tab(fr,st='2015-09-26'):
    W=pd.DataFrame({k:np.log1p(v).resample(fr).sum() for k,v in S.items()})
    for k,v in S.items():W.loc[(W.index<v.index.min()),k]=np.nan
    W['SPY']=np.log(spy.resample(fr).last()).diff();W['BTC']=np.log(b.resample(fr).last()).diff();return W[(W.index>=st)&(W.index<='2025-06-30')]
inc=list(S);W=tab('W-FRI');M=tab('ME','2015-10-31')
def pz(x,y,q=.1):
    d=pd.concat([x,y],axis=1).dropna();v=(d-d.mean())/d.std();k=v.iloc[:,1]<=v.iloc[:,1].quantile(q);return v.iloc[:,0][k].mean(),v.iloc[:,1][k].mean(),k.sum()
def act(x):return x.abs()>x.std()*.02
rows=[]
for k in inc:
    a=act(W[k].dropna()).reindex(W.index,fill_value=False);r=dict(income=k,active_wk=round(a[W[k].notna()].mean(),2))
    for y in('SPY','BTC'):
        r['wk_'+y]=W[k].corr(W[y]);r['active_'+y]=W[k][a].corr(W[y][a]);r['mth_'+y]=M[k].corr(M[y]);r['nextwk_'+y]=W[k].corr(W[y].shift(1));r['panic_'+y]=pz(W[k],W[y])[0]
    q=W.SPY<=W.SPY.quantile(.1);r['active_in_SPYpanic']=(a&q)[W[k].notna()].sum()/q[W[k].notna()].sum()
    r['crash8_mean_z']=((W[k]-W[k].mean())/W[k].std())[W.SPY.nsmallest(8).index].mean();rows.append(r)
T=pd.DataFrame(rows).set_index('income').round(2);print(T.T.to_string());T.to_csv(H+'/da3_links.csv')
print('Daily alignment: correlation of daily income with SPY same day / previous day / next day')
ds=np.log(spy).diff()
for k in('index dips','breadth trend','mergers','floating notes','catastrophe','carry','month end'):
    d=pd.concat([S[k],ds],axis=1,sort=True).dropna();print(' ',k,[round(d.iloc[:,0].corr(d.iloc[:,1].shift(i)),2) for i in(0,1,-1)])
db=np.log(b).diff();d=pd.concat([S["MINT"],db],axis=1,sort=True).dropna().loc['2015-09-19':];print('  MINT v BTC',[round(d.iloc[:,0].corr(d.iloc[:,1].shift(i)),2) for i in(0,1,-1)])
print('week end-day sensitivity, corr with SPY:');print(pd.DataFrame({d:tab(d)[inc].corrwith(tab(d).SPY) for d in('W-MON','W-WED','W-FRI')}).round(2).T.to_string())
def pr(X):
    Z=((X-X.mean())/X.std()).values;T_,N=Z.shape;C=Z.T@Z/T_;o=~np.eye(N,dtype=bool);n=max((C[o]**2-(1-C[o]**2)**2/T_).sum(),0);return round(N*N/(C**2).sum(),1),round(N*N/(N+n),1),round(N*N/C.sum(),1)
LONG=['MINT','share strength','carry','index dips','month end','catastrophe','mergers','breadth trend','floating notes']
for nm,c in(('9 long',LONG),('12 since 2020',inc)):
    X=W[c].dropna();Y=M[c].dropna();v=W.SPY.reindex(X.index)
    print(nm,'weeks',len(X),'naive/noise-corrected/VAR count',pr(X),'| monthly',len(Y),pr(Y),'| active-only filler: worst SPY fifth',pr(X[v<=v.quantile(.2)]),'| random fifth',np.mean([pr(X.sample(frac=.2,random_state=i)) for i in range(200)],0).round(1))
    # second moment about the normal mean = falling together counted
    for q in(.1,.05):
        Z=((X-X.mean())/X.std())[v<=v.quantile(q)].values;Z=Z/np.sqrt((Z**2).mean(0));C=Z.T@Z/len(Z);N=len(C);print('    worst',q,len(Z),'moves from normal mean: PR',round(N*N/(C**2).sum(),1),'VAR',round(N*N/C.sum(),1))
    # equal-risk basket: how bad in panic, vs single
    Z=((X-X.mean())/X.std());bk=Z.mean(axis=1);bk/=bk.std();wo=v.nsmallest(26).index
    e=Z.drop(columns=['MINT']).mean(axis=1);print('    share of basket variance: weekly sd %.2f of one income (independent would be %.2f); mean basket z in SPY worst 26 weeks %.2f; excl MINT v MINT corr %.2f'%(Z.mean(axis=1).std(),len(c)**-.5,bk[wo].mean(),e.corr(X.MINT)))
# signal for the joint-loss claim: number of incomes down >1 sd at once, against independent shuffles
for nm,c in(('9 long',LONG),('without index-exposed (dips,mergers,breadth,notes)',['MINT','share strength','carry','month end','catastrophe'])):
    X=W[c].dropna();Z=(X-X.mean())/X.std();n=(Z<-1).sum(axis=1)
    sh=np.array([[((lambda q:(q>=3).sum())(sum((np.roll((Z[k]<-1).values,rng.integers(8,len(Z)-8))).astype(int) for k in c)))] for _ in range(2000)])
    print(nm,'weeks with 3+ incomes down >1 sd:',(n>=3).sum(),'expected if unrelated',sh.mean().round(1),'95th',np.quantile(sh,.95),'dates',list(n[n>=4].index.strftime('%Y-%m-%d')))
print('Clusters: number of separate episodes in SPY worst 51 weeks (gap>4 weeks):',int((W.SPY.nsmallest(51).index.sort_values().to_series().diff().dt.days.fillna(99)>28).sum()))
# the exp p-values test panic_z v 0, i.e. ordinary correlation, not "extra" panic. Test extra:
from math import erfc
t=pd.read_csv('/home/user/solve/exp/panic.csv');z=t.beyond_line/t.beyond_se;t['p_extra']=[erfc(abs(x)/2**.5) for x in z];t=t.sort_values('p_extra');t['holm_extra']=(t.p_extra*np.arange(len(t),0,-1)).cummax().clip(upper=1);print(t[['income','yard','corr','panic_z','beyond_line','beyond_se','p_extra','holm_extra']].head(6).round(3).to_string());print('typical smallest visible extra panic effect (2.8 se):',round(2.8*t.beyond_se.median(),2),'sd')
