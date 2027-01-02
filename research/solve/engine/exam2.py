"""T3, opened once. Last three sessions of each month in government bond funds."""
import sys; sys.path[:0]=['/home/user/mint/research/solve/engine']; import numpy as np,pandas as pd,names
from d1lib import err
E0='/home/user/mint/research/solve/engine/'; D='/tmp/solve_eng/SEALED_bonds/'
us=pd.read_csv('/tmp/third_raw/f_DTB3.csv',index_col=0,parse_dates=True,na_values='.').DTB3.ffill()/100
def rate(a):
    f=dict(de='DE',eu='DE',uk='GB',ca='CA',au='AU',jp='JP',it='IT').get(a)
    if not f: return us
    q=pd.read_csv(f'/tmp/third_raw/f_IR3TIB01{f}M156N.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna()/100; q.index=q.index+pd.offsets.MonthBegin(1)+pd.Timedelta(days=14); return q
def events(s,a,cost,off=0,n=3):
    p=pd.read_csv(D+s+'.csv',index_col=0,parse_dates=True); p=p[~p.index.duplicated()]; p=p[p.close>0]
    if a=='us_old':
        pay=(p.adj/p.adj.shift()-p.close/p.close.shift()).clip(lower=0); pay=pay.where(pay>2e-4,0); r=p.close.pct_change()+pay.rolling(252,min_periods=200).sum().shift(1)/252; r=r[:'2002-07-31']
    else: r=p.adj.pct_change()
    r=r.where(r.abs()<.12).dropna(); x=r-rate(a).reindex(r.index,method='ffill')*r.index.to_series().diff().dt.days.fillna(1)/365
    v=x.rolling(60,min_periods=40).std().shift(3).clip(lower=2e-4); m=r.index.year*12+r.index.month; last=np.flatnonzero(np.diff(m)!=0) ; last=np.append(last,len(m)-1) if r.index[-1].day>=28 else last
    O={}
    for e in last:
        i=e+off
        if i-n+1<63 or i>=len(x): continue
        O[r.index[e].to_period('M')]=(x.values[i-n+1:i+1].sum()-cost)/v.values[i-n+1]/252**.5*.1   # position sized to a 10% yearly swing while held
    return pd.Series(O,dtype=float)
def groups(off=0,mult=1,only=('mid','long'),n=3):
    Gm={}
    for s,(a,l) in names.BONDS.items():
        if l not in only: continue
        try: e=events(s,a,(.0004 if a=='us_old' else .0006)*mult,off,n)
        except FileNotFoundError: continue
        if len(e): Gm.setdefault('euro' if a in('de','eu') else a,{})[s]=e
    return pd.DataFrame({k:pd.DataFrame(v).mean(axis=1) for k,v in Gm.items()}).sort_index(),Gm
S=lambda x:x.mean()/x.std()*12**.5
if __name__=='__main__':
    g,Gm=groups(); x=g.mean(axis=1); rep=lambda t,x:print('%-34s %.2f (%.2f) months %d, mean %.3f%% a month at 10%% swing while held'%(t,S(x),err(x,6),len(x),100*x.mean()))
    rep('T3 main',x); rep('  doubled cost',groups(mult=2)[0].mean(axis=1)); rep('  before cost',groups(mult=0)[0].mean(axis=1)); rep('  since 2015',x['2015':]); rep('  since 2020',x['2020':])
    ab=g.drop(columns='us_old').dropna(how='all'); rep('  abroad only',ab.mean(axis=1)); 
    for c in g: rep('  '+c+' '+str(list(Gm[c]))[:70],g[c].dropna())
    print('by length: '); [rep('   '+l,groups(only=(l,))[0].mean(axis=1)) for l in('short','mid','long')]
    print('same rule on other days (0 = month end):',{o:round(S(groups(off=o)[0].mean(axis=1)),2) for o in range(-13,8)})
    g.to_csv(E0+'monthly_T3.csv')
