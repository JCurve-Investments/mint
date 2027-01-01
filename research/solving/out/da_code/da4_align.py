"""Follow-up: date shifts in the income series, corrected links, slow marks, bell-curve benchmark, breadth identity."""
import io,contextlib,warnings;warnings.filterwarnings('ignore')
with contextlib.redirect_stdout(io.StringIO()): from da3_panic import *
rng=np.random.default_rng(5);ds=np.log(spy).diff();db=np.log(b).diff()
print('daily link with SPY and BTC when the income is moved by -2..+2 days (peak should be at 0)')
for k in inc:
    o=[]
    for y in(ds,db):
        o.append([round(S[k].loc['2015-09-20':].shift(i,freq='D').corr(y),2) for i in(-2,-1,0,1,2)])
    print(' ',k.ljust(15),*o)
W0=W.copy();s0=dict(S);S['index dips']=S['index dips'].shift(-1,freq='D')
W1=tab('W-FRI');print('index dips v SPY weekly: as filed %.2f, moved back one day %.2f; active weeks %.2f'%(W0['index dips'].corr(W0.SPY),W1['index dips'].corr(W1.SPY),W1['index dips'][act(W1['index dips'])].corr(W1.SPY[act(W1['index dips'])])))
for k in('index dips',):print('  panic z as filed %.2f, realigned %.2f'%(pz(W0[k],W0.SPY)[0],pz(W1[k],W1.SPY)[0]))
print('index dips v breadth, mergers, notes: filed',W0[['breadth trend','mergers','floating notes','carry']].corrwith(W0['index dips']).round(2).to_dict(),'realigned',W1[['breadth trend','mergers','floating notes','carry']].corrwith(W1['index dips']).round(2).to_dict())
print('slow marks: sum of betas on SPY this week + 4 earlier weeks, against this week only')
for k in('catastrophe','mergers','floating notes','carry','MINT','share strength','funding gap'):
    d=pd.concat([W1[k]]+[W1.SPY.shift(i).rename(i) for i in range(5)],axis=1).dropna();y=d[k].values;X=np.c_[np.ones(len(d)),d[[0,1,2,3,4]]];be,*_=np.linalg.lstsq(X,y,rcond=None);b0=np.polyfit(d[0],y,1)[0]
    bs=[]
    for _ in range(500):
        i=((rng.integers(0,len(d),len(d)//8+1)[:,None]+np.arange(8))%len(d)).ravel()[:len(d)];bs.append(np.linalg.lstsq(X[i],y[i],rcond=None)[0][1:].sum())
    sc=W1.SPY.std()/W1[k].std();print('  %s now %.2f, five weeks summed %.2f (se %.2f)'%(k,b0*sc,be[1:].sum()*sc,np.std(bs)*sc))
def cnt(Z):Z=Z/np.sqrt((Z**2).mean(0));C=Z.T@Z/len(Z);N=len(C);return N*N/(C**2).sum(),N*N/C.sum()
for nm,c in(('9 long',LONG),('12 since 2020',inc)):
  for lab,V in(('filed',W0),('realigned',W1)):
    X=V[c].dropna();Z=(X-X.mean())/X.std();v=V.SPY.reindex(X.index);q=.1;real=cnt(Z[v<=v.quantile(q)].values)
    C=np.corrcoef(np.c_[Z.values,v.values].T);Lc=np.linalg.cholesky(C+1e-9*np.eye(len(C)));B=[]
    for _ in range(300):
        G=rng.standard_normal((len(Z),len(C)))@Lc.T;m=G[:,-1]<=np.quantile(G[:,-1],q);B.append(cnt(G[m,:-1]))
    B=np.array(B);print(nm,lab,'all',pr(X),'| SPY worst tenth, falls counted PR %.1f VAR %.1f; bell-curve world %.1f (%.1f-%.1f) / %.1f (%.1f-%.1f)'%(*real,B[:,0].mean(),*np.quantile(B[:,0],[.05,.95]),B[:,1].mean(),*np.quantile(B[:,1],[.05,.95])))
o=np.loadtxt if False else None
t=pd.read_csv('/home/user/solve/exp/weekly.csv',index_col=0);print('largest gap between my weekly table and theirs, per series:',{k:float(np.nanmax(np.abs(t[k].values-W0[k].reindex(pd.to_datetime(t.index)).values)).round(5)) for k in inc})
def enb(X):C=X.corr().values;return round((len(C)**2)/(C**2).sum(),1),round(len(C)**2/C.sum(),1)
for nm,c in(('9 long',LONG),('12',inc)):
    X=t[c].dropna();v=t.SPY.loc[X.index];print('their table, their formula',nm,enb(X),'worst fifth',enb(X[v<=v.quantile(.2)]))
print('idle: weeks active',{k:round(act(W0[k].dropna()).mean(),2) for k in inc})
# idle dilution: link if the income were always on = active-week link; also joint active count
print('mean number of the 12 incomes active in a week',round(sum(act(W0[k].dropna()).reindex(W0['2020-05':].index).astype(float) for k in inc).mean(),1))
print('episodes: SPY worst 51 weeks, share falling in 2018,2020,2022,2025:',round(pd.Series(W0.SPY.nsmallest(51).index.year).isin([2018,2020,2022,2025]).mean(),2))
print('\nBreadth identity: proof time = 7.85 / Sharpe^2, Sharpe = link*sqrt(52*independent markets)')
for l in(.05,.03,.02,.01):
    print(' link',l,{n:(round(l*(52*n)**.5,2),round(7.85/(l*l*52*n),1)) for n in(1,9,20,50,200)},'(Sharpe before costs, years)')
