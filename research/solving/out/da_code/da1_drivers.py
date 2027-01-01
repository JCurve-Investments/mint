"""Weekly same-time drivers, and next-week forecasts, rebuilt from raw. Dollar = Fed broad index (theirs: 4 currency funds)."""
from da_common import *
rng=np.random.default_rng(7); L=np.log
et=cut(pd.read_csv(R+'e8/raw/mind/etf22.csv',index_col=0,parse_dates=True)); days=yf('SPY').index
P=pd.DataFrame(index=days)
P['GOLD']=L(yf('GLD')); P['BTC']=L(btc16().reindex(days)); P['shares']=L(yf('SPY')); P['tech']=L(et.QQQ)
P['dollar']=-(.65*L(et.FXE)+.15*L(et.FXY)+.13*L(et.FXB)+.07*L(et.FXA)); P['dollarFed']=L(fred('DTWEXBGS').reindex(days))
P['real10']=fred('DFII10').reindex(days); P['infl10']=fred('T10YIE').reindex(days); P['y2']=fred('DGS2').reindex(days); P['vix']=L(yf('VIX','close').reindex(days)); P['credit']=fred('BAA10Y').reindex(days); P['oil']=L(et.USO)
f=pd.read_csv(R+'ext/binance_btcusdt_funding.csv',parse_dates=['time']).set_index('time').last_funding_rate; f.index=f.index.round('h'); f=cut(f)
g=f.rolling(3).mean(); g=g[g.index.hour==16]; g.index=g.index.normalize(); P['funding']=g.reindex(days)
P=P.ffill(limit=3)
OUTG=['dollar','real10','infl10','y2','shares','vix','credit','oil']; OUTB=['tech','vix','dollar','real10','infl10','y2','GOLD']
def wk(a,dr,s,e='2025-06-30',day='W-WED'): return P.loc[s:e,[a]+dr].resample(day).last().diff().dropna()
def blk(n,b=8): return ((rng.integers(0,n,n//b+1)[:,None]+np.arange(b))%n).ravel()[:n]
from itertools import permutations
def shap(W,a,dr,B=300):
    C=W[[*dr,a]].corr().values;p=len(dr);sh=np.zeros(p)
    memo={}
    def r(S):
        S=tuple(sorted(S))
        if S not in memo: memo[S]=0 if not S else C[p,list(S)]@np.linalg.solve(C[np.ix_(S,S)],C[p,list(S)])
        return memo[S]
    for _ in range(3000):
        o=rng.permutation(p)
        for i,k in enumerate(o): sh[k]+=r(o[:i+1])-r(o[:i])
    return pd.Series(sh/3000*100,dr)
def loyo(W,a,dr):
    e=0
    for y in W.index.year.unique():
        t=W[W.index.year!=y];u=W[W.index.year==y];b=np.linalg.lstsq(np.c_[np.ones(len(t)),t[dr]],t[a],rcond=None)[0];e+=((u[a]-np.c_[np.ones(len(u)),u[dr]]@b)**2).sum()
    return 1-e/((W[a]-W[a].mean())**2).sum()
print('panel ends',P.index.max().date())
for a,dr,s in(('GOLD',OUTG,'2008-06-01'),('BTC',OUTB,'2020-01-01'),('BTC',OUTB+['funding'],'2020-01-01')):
    W=wk(a,dr,s);x=r2(W[a].values,W[dr].values); print('\n',a,len(dr),'drivers n',len(W),'R2 %.3f adj %.3f left-out-year %.3f'%(x,adj(x,len(W),len(dr)),loyo(W,a,dr)))
    print(pd.DataFrame({'link':W[dr].corrwith(W[a]).round(2),'%/sd':(W[dr].corrwith(W[a])*W[a].std()*100).round(2),'share':shap(W,a,dr).round(1)}).T.to_string())
    d=[k if k!='dollar' else 'dollarFed' for k in dr];V=wk(a,d,s);print('   with Fed broad dollar adj R2 %.3f; dollar link %.2f'%(adj(r2(V[a].values,V[d].values),len(V),len(d)),V[a].corr(V.dollarFed)))
print('\nBTC outside share by window, week end-day and driver set (adjusted R2)')
for nm,dr in(('7 outside',OUTB),('tech only',['tech']),('tech,vix,dollar',['tech','vix','dollar'])):
  for day in('W-MON','W-TUE','W-WED','W-THU','W-FRI'):
    o=[]
    for s,e in(('2020-01-01','2022-12-31'),('2020-04-15','2022-12-31'),('2023-01-01','2025-06-30'),('2024-01-01','2025-06-30')):
        W=wk('BTC',dr,s,e,day);o.append(round(100*adj(r2(W.BTC.values,W[dr].values),len(W),len(dr)),1))
    print(nm,day,'2020-22',o[0],'| ex spring 2020',o[1],'| 2023-25H1',o[2],'| 2024-25H1',o[3])
A=wk('BTC',OUTB,'2020-01-01','2022-12-31');B=wk('BTC',OUTB,'2023-01-01')
ad=lambda W,k=OUTB:adj(r2(W.BTC.values,W[k].values),len(W),len(k))
for k in(OUTB,['tech']):
    a=[ad(A.iloc[blk(len(A))],k) for _ in range(2000)];b=[ad(B.iloc[blk(len(B))],k) for _ in range(2000)]
    print(len(k),'drivers boot 5-95%: 2020-22',np.quantile(a,[.05,.95]).round(2),'2023-25',np.quantile(b,[.05,.95]).round(2),'(biased up by resampling)')
# does a common R2 fit? permutation of 8-week blocks between eras
Z=pd.concat([A,B]);n=len(Z);d0=ad(A)-ad(B);bl=[np.arange(i,min(i+8,n)) for i in range(0,n,8)];c=0
for _ in range(2000):
    o=np.concatenate([bl[i] for i in rng.permutation(len(bl))]);z=Z.iloc[o];c+=ad(z.iloc[:len(A)])-ad(z.iloc[len(A):])>=d0
print('era difference %.3f, one-sided block permutation p %.3f'%(d0,c/2000))
Dd=P.loc['2020':,['BTC']+OUTB].diff().dropna();
for s,e in(('2020','2022'),('2023','2025')): q=Dd.loc[s:e];print('daily adj R2',s,e,round(ad(q),3))
W=wk('BTC',OUTB,'2020-01-01');print('tech link by year, weekly mean over 5 week-ends',{y:round(np.mean([ (lambda q:q.BTC.corr(q.tech))(wk('BTC',['tech'],f'{y}-01-01',f'{y}-12-31',k)) for k in('W-MON','W-TUE','W-WED','W-THU','W-FRI')]),2) for y in range(2020,2026)})
print('\nNEXT WEEK: this week -> next week (non-overlapping), HAC-free t since no overlap; expanding out-of-sample R2 against mean')
ps=[]
for a,dr,s in(('GOLD',OUTG,'2008-06-01'),('BTC',OUTB+['funding'],'2020-01-01')):
    o=[]
    for k in dr:
        l=[]
        for day in('W-MON','W-TUE','W-WED','W-THU','W-FRI'):
            W=wk(a,dr,s,day=day);l.append(W[k].iloc[:-1].reset_index(drop=True).corr(W[a].iloc[1:].reset_index(drop=True)))
        n=len(W)-1;o.append((k,round(np.mean(l),3),round(min(l),3),round(max(l),3),round(1/n**.5,3)))
    W=wk(a,dr,s)
    def oos(cols,lam=0):
        Y=W[a].values[1:];X=((W[cols]-W[cols].mean())/W[cols].std()).values[:-1];nu=de=0
        for i in range(104,len(Y)):
            mu=Y[:i].mean();b=np.linalg.solve(X[:i].T@X[:i]+lam*np.eye(len(cols)),X[:i].T@(Y[:i]-mu));nu+=(Y[i]-mu-X[i]@b)**2;de+=(Y[i]-mu)**2
        return 1-nu/de
    print(a,'driver, mean link over 5 week-ends, min, max, se');print(pd.DataFrame(o).to_string(index=False,header=False))
    print('  all drivers OOS R2 %.3f; heavy shrink (ridge 5n) %.4f; top driver %.3f'%(oos(dr),oos(dr,5*len(W)),oos([dr[0]])))
