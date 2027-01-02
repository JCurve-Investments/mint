"""T3 with the payout fault mended (after the look), then the US month-end rule and its fit with MINT. Description."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import exam2,names
from d1lib import *
E0='/home/user/mint/research/solve/engine/'; S=exam2.S; us=exam2.us; f=lambda x:'%.2f (%.2f) n %d'%(S(x),err(x,6),len(x))
def mended(s):
    p=pd.read_csv(exam2.D+s+'.csv',index_col=0,parse_dates=True); p=p[~p.index.duplicated()]; p=p[p.close>0]; pay=(p.adj/p.adj.shift()-p.close/p.close.shift()).clip(lower=0); big=pay.where(pay>.015,0); sm=pay.where((pay>2e-4)&(pay<=.015),0); return (p.close.pct_change()+big+sm.rolling(252,min_periods=200).sum().shift(1)/252)
def ev(r,cost,off=0,loc=None):
    r=r.where(r.abs()<.12).dropna(); x=r-us.reindex(r.index,method='ffill')*r.index.to_series().diff().dt.days.fillna(1)/365; v=x.rolling(60,min_periods=40).std().shift(3).clip(lower=2e-4); last=np.flatnonzero(np.diff(r.index.year*12+r.index.month)!=0)
    return pd.Series({r.index[e].to_period('M'):(x.values[e+off-2:e+off+1].sum()-cost)/v.values[e+off-2]/252**.5*.1 for e in last if e+off>65 and e+off<len(x)},dtype=float)
L=['VUSTX','VFITX','PRULX','FGOVX','WHOSX']
def usg(c=.0004,off=0): return pd.DataFrame({s:ev(mended(s)[:'2002-07-31'],c,off) for s in L}).mean(axis=1)['1986':'2002-07']
def full(m=1,off=0): g,_=exam2.groups(off=off,mult=m); g['us_old']=usg(.0004*m,off).reindex(g.index); return g.dropna(how='all')['1986':]
if __name__=='__main__':
    for s in L: print(s,f(ev(mended(s)['1985-06':'2002-07-31'],.0004)))
    g=full(); x=g.mean(axis=1); print('T3 mended',f(x),'| doubled',f(full(2).mean(axis=1)),'| before cost',f(full(0).mean(axis=1)),'| since 2015',f(x['2015':]),'| US old',f(g.us_old.dropna()),'double',f(usg(.0008)))
    print('  before 2003 all',f(x[:'2002-07']),' after',f(x['2002-08':])); x.to_csv(E0+'monthly_T3_mended.csv')
    print('US old, other days',{o:round(S(usg(off=o)),2) for o in range(-13,8)})
    O=lambda s:pd.read_csv('/tmp/solve_eng/open/'+s+'.csv',index_col=0,parse_dates=True)
    print('TLT+IEF, other days',{o:round(S((ev(O('TLT').adj.pct_change(),.0004,o)+ev(O('IEF').adj.pct_change(),.0004,o)).dropna()),2) for o in range(-13,8)})
    u=pd.concat([g.us_old[:'2002-07'].dropna(),((ev(O('TLT').adj.pct_change(),.0004)+ev(O('IEF').adj.pct_change(),.0004))/2).dropna()]); u=u[~u.index.duplicated()]; print('US 1986-2025 joined',f(u),'double cost about',f(u-.0004/.006/252**.5*.1))
    print('by year, % at 10% swing while held:',(100*u.groupby(u.index.year).sum()).round(1).to_dict())
    print('months won %.0f%%, worst month %.1f%%, without best 12 months %.2f'%(100*(u>0).mean(),100*u.min(),S(u.drop(u.nlargest(12).index))))
    # holdable: TLT, bought at the close before the last three sessions, sold at the month's last close
    a,b=[pd.read_csv(E1,index_col=0,parse_dates=True) for E1 in('/home/user/mint/research/bottle2/base_btc.csv','/home/user/mint/research/bottle2/base_gold.csv')]
    for nm in('TLT','IEF'):
        r=O(nm).adj.pct_change(); z=r-us.reindex(r.index,method='ffill')*r.index.to_series().diff().dt.days/365; last=np.flatnonzero(np.diff(r.index.year*12+r.index.month)!=0); last=np.append(last,len(r)-1); w=pd.Series(0.,r.index)
        for i in last: w.iloc[max(i-2,0):i+1]=1
        for cost in(1,2): d=(z*w-.0002*cost*w.diff().abs().fillna(0)).fillna(0); print(nm,'cost x%d: a year %.2f%%, swing %.2f%%, reward %.2f, worst fall %.1f%%'%(cost,d.mean()*25200,d.std()*25200**.5*10/10**1*10**0 if 0 else d.std()*252**.5*100,d.mean()/d.std()*252**.5,100*((1+d).cumprod()/(1+d).cumprod().cummax()-1).min()),'since 2015 %.2f'%(lambda q:q.mean()/q.std()*252**.5)(d['2015':]))
        d=(z*w-.0002*w.diff().abs().fillna(0)).fillna(0)
        m=pd.concat([a.e1,b.e1],axis=1,keys=['a','b']); m=m['2015-10':]; dd=d.reindex(m.index).fillna(0); mm=m.fillna(0).mean(axis=1); M1=(1+mm).resample('ME').prod()-1; D1=(1+dd).resample('ME').prod()-1; W=M1.nsmallest(10).index
        print('   link with MINT month %.2f (error %.2f), five days %.2f; ten worst MINT months: MINT %.1f%%, this %.2f%% = %.2f yearly swings (allowed -.5)'%(M1.corr(D1),1/len(M1)**.5,mm.rolling(5).sum()[::5].corr(dd.rolling(5).sum()[::5]),100*M1[W].sum(),100*D1[W].sum(),D1[W].sum()/(d.std()*252**.5)),' gold half since 2006 link %.2f'%((1+b.e1).resample('ME').prod()-1).corr((1+d).resample('ME').prod()-1))
    for n in('daily_T2','daily_T4'):
        t=pd.read_csv(E0+n+'.csv',index_col=0,parse_dates=True).iloc[:,0].resample('ME').sum(); print(n,'link with MINT by month %.2f'%M1.corr(t))
    t=pd.read_csv(E0+'monthly_T1.csv',index_col=0,parse_dates=True); print('T1 link %.2f; in the ten worst %.2f yearly swings'%(M1.corr(t.net),t.net.reindex(W).sum()/(t.net.std()*12**.5)))
