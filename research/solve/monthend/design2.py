from main import *
a=pd.read_csv('/tmp/me_dl/auc/all.csv',low_memory=False,parse_dates=['auction_date','issue_date','maturity_date']); a=a[a.type.isin(['Note','Bond'])&(a.test_auction!='yes')]; a['amt']=a.sold_excluding_fed_usd.fillna(a.sold_usd)/1e9; a['cpn']=pd.to_numeric(a.coupon_pct,errors='coerce')/100; a=a.dropna(subset=['amt','cpn'])
size=pd.read_csv(H+'dose.csv',index_col=0)['size']; size.index=pd.PeriodIndex(size.index,freq='M')
def payout(p,kind):
    me=p.end_time.normalize(); d0,d1=(pd.Timestamp(p.year,p.month,13),pd.Timestamp(p.year,p.month,17)) if kind=='mid' else (pd.Timestamp(p.year,p.month,28) if p.month!=2 else pd.Timestamp(p.year,2,27),me+pd.Timedelta(days=1))
    o=a[(a.issue_date<d0)&(a.maturity_date>=d0)]; md=o.maturity_date; prin=o.amt[(md>=d0)&(md<=d1)].sum(); day=md.dt.day; mk=(day.between(13,17) if kind=='mid' else (day>=27)|(day<=1)); mm=(md.dt.month-(day<=1).astype(int)-p.month)%6==0
    return (prin+(o.cpn*o.amt)[mk&mm].sum()/2)/size.get(p,np.nan)*100
P=pd.period_range('1986-01','2025-06',freq='M'); Q=pd.DataFrame({k:[payout(p,k) for p in P] for k in('mid','end')},P); print('payout % of index: by month of year'); print(Q.groupby(Q.index.month).mean().round(2).T.to_string()); print(Q.groupby(Q.index.year).mean().round(2).iloc[::4].T.to_string())
def midwin(net=True,shift=0):
    o=[]
    for c in('B10','B30'):
        x=X[c].dropna(); v=.10/vol(x); r=(x*v); ix=x.index; z={}
        for p in P:
            t=ix.searchsorted(pd.Timestamp(p.year,p.month,15))-shift
            if t<len(ix) and t>3: z[p]=r.iloc[t-2:t+1].sum()-(.0004*v.iloc[t] if net else 0)
        o.append(pd.Series(z))
    return pd.concat(o,axis=1).mean(axis=1)
w=(Q.mid/Q.end.rolling(24).median().shift(1)).clip(upper=1); m=midwin(); y=(m*w)['1988':]
print('MAIN design 2: %.2f (%.2f) n %d; mean weight %.2f'%(*reward(y),len(y),w['1988':].mean()),'| unweighted %.2f (%.2f)'%reward(m['1988':]),'| 1988-2002 %.2f 2002- %.2f 2015- %.2f'%tuple(reward(y[s],500)[0] for s in(slice('1988','2002-07'),slice('2002-08','2025-06'),slice('2015','2025-06'))))
rf=m[m.index.month%3==2]; print('  Feb May Aug Nov alone: mean %.3f%% (%.3f)'%(100*rf['1988':].mean(),100*rf['1988':].std()/len(rf['1988':])**.5),' others %.3f%%'%(100*m[m.index.month%3!=2]['1988':].mean()))
g=midwin(False)*100; e_=comb()*100
d=pd.concat([pd.DataFrame(dict(y=g,pay=Q.mid,k=1.)),pd.DataFrame(dict(y=e_.reindex(P),pay=Q.end,k=0.))]).sort_index().dropna(); b,e,n=reg(d.y,pd.DataFrame(dict(pay=d.pay,k=d.k)).set_axis(d.index)) if d.index.is_unique else (None,)*3
if b is None:
    A=d.reset_index(names='m'); yr=A.m.dt.year.values; f=lambda q:ols(q[:,0],q[:,1:]); V=A[['y','pay','k']].values; b=f(V); r=np.random.default_rng(3); G=[V[yr==u] for u in np.unique(yr)]; e=np.std([f(np.concatenate([G[i] for i in r.integers(0,len(G),len(G))])) for _ in range(3000)],0); n=len(V)
print('slope on payout (per 1%% of index) %.3f (%.3f); level month end %.3f (%.3f); 15th less month end %.3f (%.3f)'%(b[1],e[1],b[0],e[0],b[2],e[2])); 
me=e_.reindex(P); b,e,n=reg(me,Q[['end']]); print('month ends alone: slope on payout %.3f (%.3f)'%(b[1],e[1]))
s=yahoo('GSPC').close; ss=s.groupby(s.index.to_period('M')).apply(lambda q:q.iloc[-4] if len(q)>4 else np.nan); l=s.groupby(s.index.to_period('M')).last().shift(1); up=(ss/l-1).reindex(P); print('shares up before the window: pay %.3f%% n %d; down %.3f%% n %d; link %.2f'%(me[up>0].mean(),(up>0).sum(),me[up<=0].mean(),(up<=0).sum(),me.corr(up)))
for s_,T_ in(('DSWP10','A10'),('DSWP30','A30')):
    try:
        q=parbond(fred(s_).dropna(),int(s_[4:])); q=q-bill(q.index); z=pd.concat([months(q.dropna()),months((q-X[T_]).dropna())],axis=1).dropna()*100; print(s_,str(z.index[0]),str(z.index[-1]),'swap pay %.3f%% (%.3f); swap less Treasury %.3f%% (%.3f)'%(z[0].mean(),z[0].std()/len(z)**.5,z[1].mean(),z[1].std()/len(z)**.5))
    except Exception as ex: print(s_,ex)
q=me['2001-11':'2006-01']; print('no 30-year bonds sold, Nov 2001-Jan 2006: %.3f%% (%.3f) n %d'%(q.mean(),q.std()/len(q)**.5,len(q)))
pd.DataFrame(dict(monthend=me,mid=y*100)).to_csv(H+'monthly_design2.csv')
