"""Own rebuild of F5: nine old gold clues, signs from the ORIGINAL programs (p226 mind/core, early/c_gold, resolve153 a_fut, bottle2 gold)."""
import sys; sys.dont_write_bytecode=True
import numpy as np,pandas as pd,openpyxl
from scipy.stats import rankdata
E=pd.Timestamp('2025-07-01'); Yd='/tmp/facts/y/'
def Y(s): d=pd.read_csv(Yd+s+'.csv',parse_dates=['date']); d=d[(d.date<E)&(d.close>0)].drop_duplicates('date',keep='last').set_index('date').sort_index(); return d
def on(s,ix,lim=7): s=s.dropna(); s=s[~s.index.duplicated(keep='last')].sort_index(); return s.reindex(ix.union(s.index)).ffill(limit=lim).reindex(ix)
def unit(x,n=500,mp=120): return (x/x.rolling(n,min_periods=mp).std()).clip(-3,3)
g=Y('GLD'); ix=g.index; c=g.adj if 'adj' in g else g.close; l=np.log(c); C={}
ry=pd.read_csv('/tmp/facts/misc/DFII10.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna(); ry=ry[ry.index<E]; ry.index+=pd.offsets.BDay(1)
C['real']=-np.tanh(on(ry-ry.shift(63),ix)/.5)
dx=Y('DX-Y.NYB').close; C['dollar']=-np.tanh(on(dx/dx.shift(63)-1,ix)/.08)
t=pd.read_parquet('/tmp/core/income/cot.parquet'); t=t[t.m=='GC']; t.index=pd.to_datetime(t.report_date_as_yyyy_mm_dd.str[:10]); t=t.sort_index(); t=t[~t.index.duplicated()]
n=(pd.to_numeric(t.noncomm_positions_long_all)-pd.to_numeric(t.noncomm_positions_short_all))/pd.to_numeric(t.open_interest_all); z=(n-n.rolling(156,min_periods=52).mean())/n.rolling(156,min_periods=52).std(); z.index+=pd.Timedelta(days=6); C['crowd']=-on(z[z.index<E],ix,10)
vx=Y('_VIX').close; C['vix']=-np.tanh((20-on(vx,ix))/8)
wb=openpyxl.load_workbook('/mnt/project-files/flowgold_raw/wgc_gold_premiums_2026-12-18.xlsx',read_only=True,data_only=True); gc=Y('GC_F').close; fri=pd.date_range('2003-07-04','2025-06-27',freq='W-FRI'); P={}
for k,sh,sg in(('cn','Chinese premiums-discounts',1),('in','Indian premiums-discounts',-1)):
    q={}
    for r in wb[sh].iter_rows(values_only=True):
        if hasattr(r[0],'year') and pd.Timestamp(r[0])<E and isinstance(r[1],(int,float)): q[pd.Timestamp(r[0])]=float(r[1])
        elif isinstance(r[0],str) and r[0][:2]=='20' and pd.Timestamp(r[0])<E and isinstance(r[1],(int,float)): q[pd.Timestamp(r[0])]=float(r[1])
    s=pd.Series(q).sort_index(); s=1e4*s/gc.reindex(s.index,method='ffill'); s.index+=pd.Timedelta(days=7); s=on(s,fri,10); P[k+'l']=sg*(s-s.rolling(52,min_periods=26).mean())/s.rolling(52,min_periods=26).std(); d=s-s.shift(4); P[k+'c']=sg*d/d.expanding(52).std()
w=pd.DataFrame(P).clip(-3,3).mean(axis=1); C['wgc']=on(w,ix,7)
r=l.diff(); v=np.sqrt((r**2).ewm(halflife=20,min_periods=60).mean()); m=lambda k,h:np.tanh((l-l.shift(k-h))/(v*k**.5)); K=(21,63,126,252)
C['funds']=(sum(m(k,5) for k in K)-sum(m(k,0) for k in K))/4/v*v.rolling(250,min_periods=120).median()
h=pd.read_excel('/tmp/facts/misc/gld.xlsx',sheet_name='US GLD Historical Archive').iloc[:,[0,2,6,8]]; h.columns=['d','ozps','prem','oz']; h.d=pd.to_datetime(h.d,errors='coerce',format='mixed'); h=h.dropna(subset=['d']).set_index('d').apply(pd.to_numeric,errors='coerce').sort_index(); h=h[(h.index<E)&(h.oz>0)&(h.ozps>0)]; h=h[~h.index.duplicated()].reindex(ix)
f=np.log(h.oz/h.ozps).diff().clip(-.05,.05)
def rollres(y,X,W=500,mp=250):
    A=np.c_[np.ones(len(X)),X.values]; yy=y.values; ok=np.isfinite(A).all(1)&np.isfinite(yy); o=np.full(len(yy),np.nan); A0=np.where(ok[:,None],A,0); y0=np.where(ok,yy,0)
    for i in range(mp,len(yy)):
        if not ok[i]: continue
        a=max(0,i-W); 
        if ok[a:i].sum()<mp: continue
        b=np.linalg.lstsq(A0[a:i],y0[a:i],rcond=None)[0]; o[i]=yy[i]-A[i]@b
    return pd.Series(o,y.index)
fl=rollres(f.rolling(5).sum(),pd.DataFrame(dict(a=l.diff(5),b=l.diff(20).shift(5),c=l.diff(60).shift(5),d=l.diff()))); C['flow']=fl.shift(1)      # bars public next morning
pr=h.prem.rolling(5).mean(); C['prem']=(pr-pr.rolling(250,min_periods=120).median())/h.prem.rolling(250,min_periods=120).std()
f_=g.open*(c/g.close); ng=np.log(f_)-l.shift(1); dy=l-np.log(f_); C['night']=(ng-dy).rolling(60).sum()
U=pd.DataFrame({k:unit(x) for k,x in C.items()})
# extras a fair chooser could have taken
X={}; X['calm']=unit(-np.log(v/v.rolling(252,min_periods=100).median()).clip(-2,2)*2)
def fwd(h=5,lag=1,l=l): return l.shift(-h-lag)-l.shift(-lag)
def rl(u,y):
    d=pd.DataFrame(dict(u=u,y=y)).dropna(); return np.corrcoef(rankdata(d.u),rankdata(d.y))[0,1]
def link(u,y,a='2006-01-01',b='2025-07-01',mon=1,n=1000,seed=1):
    d=pd.DataFrame(dict(u=u,y=y))[a:b].dropna(); R=np.random.default_rng(seed); x=rankdata(d.u); z=rankdata(d.y); x=x-x.mean(); z=z-z.mean(); r=(x@z)/np.sqrt((x@x)*(z@z)); k=((d.index.year*12+d.index.month-1)//mon); _,k=np.unique(k,return_inverse=True); m=k.max()+1
    S=np.c_[np.bincount(k,x*z),np.bincount(k,x*x),np.bincount(k,z*z),np.bincount(k,x),np.bincount(k,z),np.bincount(k)]; q=S[R.integers(0,m,(n,m))].sum(1); N=q[:,5]; rr=(q[:,0]-q[:,3]*q[:,4]/N)/np.sqrt((q[:,1]-q[:,3]**2/N)*(q[:,2]-q[:,4]**2/N)); return r,rr.std()
def shift_sd(u,y,a='2006-01-01',b='2025-07-01'):
    d=pd.DataFrame(dict(u=u,y=y))[a:b].dropna(); x=rankdata(d.u); z=rankdata(d.y); x-=x.mean(); z-=z.mean(); f=np.fft.ifft(np.fft.fft(z)*np.conj(np.fft.fft(x))).real/np.sqrt((x@x)*(z@z)); return f[250:-250].std(),(f[250:-250]>=f[0]).mean()
def pool(U,mn=5): return U.mean(axis=1).where(U.notna().sum(axis=1)>=mn)
u=pool(U)
if __name__=='__main__':
    F=lambda t:'%+.3f (%.3f)'%t; y=fwd()
    print('pool',F(link(u,y)),'3-month blocks',F(link(u,y,mon=3)),'6',F(link(u,y,mon=6)),'shift sd, share',shift_sd(u,y),'n',(u['2006':]).notna().sum())
    for lag in(0,1,2,3,5): print(' lag',lag,F(link(u,fwd(5,lag))),end=''); 
    print('\n halves',F(link(u,y,'2006','2015-12-31')),F(link(u,y,'2016')),'horizon 1,10,20',[F(link(u,fwd(k),mon=3)) for k in(1,10,20)])
    print(' single',{k:F(link(U[k],y)) for k in U}); print(' clue links',U['2006':].corr(method='spearman').round(2).to_string())
    print(' drop one',{k:round(link(pool(U.drop(columns=k),4),y)[0],3) for k in U})
    import itertools; D={a+'+'+b:link(pool(U.drop(columns=[a,b]),4),y) for a,b in itertools.combinations(U,2)}; s=sorted(D.items(),key=lambda q:q[1][0])[:4]; print(' drop two, worst',[(a,F(b)) for a,b in s])
    print(' without night (its parent I4 was REJECTED)',F(link(pool(U.drop(columns='night'),4),y)),' with calm',F(link(pool(U.join(pd.DataFrame(X))),y)),' calm for night',F(link(pool(U.drop(columns='night').join(pd.DataFrame(X)),4),y)))
    print(' years',{yr:round(rl(u[str(yr)],y[str(yr)]),2) for yr in range(2006,2026)})
    # net of past moves
    d=pd.DataFrame(dict(u=u,y=y,a=l.diff(),b=l.diff(5),c=l.diff(20)))['2006':].dropna(); A=np.c_[np.ones(len(d)),d[['a','b','c']].rank()]; q=lambda s:s.rank()-A@np.linalg.lstsq(A,s.rank(),rcond=None)[0]; print(' net of past moves',round(np.corrcoef(q(d.u),q(d.y))[0,1],3))
    print(' non-overlapping 5-day steps, 5 starts',[round(rl(u['2006':].iloc[k::5],y['2006':].iloc[k::5]),3) for k in range(5)])
    a=pd.read_csv('/home/user/mint/research/doors/facts/f5_daily.csv',index_col=0,parse_dates=True); print(a.columns.tolist(),len(a)); print(' link with author days',{k:round(a[k].corr(u.reindex(a.index)),3) for k in a.columns if a[k].dtype==float})
    U.assign(pool=u).to_pickle('/tmp/rv/f5.pkl')
