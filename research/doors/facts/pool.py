"""F5: nine old clues, signs as written then, equal weight. F6, F7 in dates.py"""
import sys,pickle,openpyxl; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from lib import *
g=Y('GLD'); gc=Y('GC=F').close; G0=pd.concat([gc[:'2004-11-17']*g.close.iloc[0]/gc['2004-11-18':].iloc[0],g.close]); M='/tmp/facts/misc/'
COT=pd.read_parquet('/tmp/core/income/cot.parquet')
COT['m']=COT.m.astype(str); print('cot names',[m for m in COT.m.unique() if m[:2] in('GC','SI','HG','PL','PA')])
def cotz(m,n=156,mp=52):
    c=COT[COT.m.isin([m,m+'F'])]; c=c.set_index(pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10])).sort_index(); f=lambda k:pd.to_numeric(c[k],errors='coerce'); x=(f('noncomm_positions_long_all')-f('noncomm_positions_short_all'))/f('open_interest_all'); x=x[~x.index.duplicated()].dropna(); z=(x-x.rolling(n,min_periods=mp).mean())/x.rolling(n,min_periods=mp).std(); av=z.index+pd.Timedelta(days=6)
    for a,e,d in(('2013-10-01','2013-10-22','2013-11-04'),('2018-12-24','2019-02-26','2019-03-11'),('2023-01-31','2023-03-14','2023-03-27')): av=av.where(~((z.index>=a)&(z.index<=e)),pd.Timestamp(d))
    s=pd.Series(z.values,av).dropna(); return s[~s.index.duplicated(keep='last')]
def on(s,ix,lim=5): s=s.dropna(); s=s[~s.index.duplicated(keep='last')].sort_index(); return s.reindex(ix.union(s.index)).ffill(limit=lim).reindex(ix)
def std0(x,n=500,mp=120): return (x/x.rolling(n,min_periods=mp).std()).clip(-3,3)
def trendf(c,K=(21,63,126,252)):
    l=np.log(c); r=l.diff(); v=np.sqrt((r**2).ewm(halflife=20,min_periods=60).mean()); m=lambda k,h:np.tanh((l-l.shift(k-h))/(v*k**.5)); a=sum(m(k,0) for k in K)/len(K)/v; z=sum(m(k,5) for k in K)/len(K)/v; return ((z-a)*v.rolling(250,min_periods=120).median()).dropna()
def night(f):
    y=Y(f); k=y.adj/y.close; o=y.open*k; n=np.log(o/y.adj.shift(1)); d=np.log(y.adj/o); return (n-d).clip(-.1,.1).rolling(60).sum()
def wgc():
    wb=openpyxl.load_workbook('/mnt/project-files/flowgold_raw/wgc_gold_premiums_2026-12-18.xlsx',read_only=True,data_only=True); S={}
    for k,sh in(('china','Chinese premiums-discounts'),('india','Indian premiums-discounts')):
        q={}
        for r in wb[sh].iter_rows(values_only=True):
            try: d=pd.Timestamp(r[0])
            except Exception: continue
            if r[0] is None or d is pd.NaT or d>=END: continue
            if isinstance(r[1],(int,float)): q[d]=float(r[1])
        S[k]=pd.Series(q).sort_index()
    fri=pd.date_range('2003-07-04','2025-06-27',freq='W-FRI'); P={}
    for k,s in S.items(): q=1e4*s/gc.reindex(s.index,method='ffill'); q.index=q.index+pd.Timedelta(days=7); q=q.reindex(q.index.union(fri)).ffill(limit=10).reindex(fri); sg=1 if k=='china' else -1; P[k+'l']=sg*((q-q.rolling(52,min_periods=26).mean())/q.rolling(52,min_periods=26).std()); c=q-q.shift(4); P[k+'c']=sg*c/c.expanding(52).std()
    return pd.DataFrame(P).clip(-3,3).mean(axis=1)
def gldfile():
    d=pd.read_excel(M+'gld.xlsx',sheet_name='US GLD Historical Archive'); d.columns=['date','close','ozps','nav1030','ind415','mid415','prem','vol','oz','tonnes','tna']; d['date']=pd.to_datetime(d.date,format='%d-%b-%Y',errors='coerce'); d=d[d.date.notna()&(d.date<END)].set_index('date').sort_index(); return d.apply(lambda s:pd.to_numeric(s.astype(str).str.replace('[$,%]','',regex=True),errors='coerce'))
def flow5(h,c,H=5,W=500):
    r=np.log(c).diff(); sh=h.oz/h.ozps; fl=np.log(sh[sh.notna()]).diff().clip(-.05,.05).reindex(c.index).fillna(0.); F=fl.rolling(H).sum(); X=pd.DataFrame(dict(k=1.,a=r.rolling(H).sum(),b=r.rolling(20).sum().shift(H),c=r.rolling(60).sum().shift(H),d=r)); ok=X.notna().all(axis=1)&F.notna(); x=X[ok].values; y=F[ok].values; A=np.cumsum(np.einsum('ij,ik->ijk',x,x),0); B=np.cumsum(x*y[:,None],0); e=np.full(len(y),np.nan)
    for i in range(250+H,len(y)): e[i]=y[i]-x[i]@np.linalg.solve(A[i-H]-(A[i-H-W] if i-H>=W else 0)+1e-9*np.eye(5),B[i-H]-(B[i-H-W] if i-H>=W else 0))
    return pd.Series(e,index=X.index[ok]).reindex(c.index)
ry=pd.read_csv(M+'DFII10.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna(); ry=ry[ry.index<END]; ry.index=ry.index+pd.offsets.BDay(1)
dx=Y('DX-Y.NYB').close; vx=Y('^VIX').close
def macro(ix): a=on(ry,ix); return dict(real=std0(-np.tanh((a-on(ry.shift(63),ix))/.5)),dollar=std0(-np.tanh((on(dx,ix)/on(dx.shift(63),ix)-1)/.08)),vix=std0(-np.tanh((20-on(vx,ix))/8)))
def clues():
    ix=g.index; h=gldfile(); O=macro(ix); O['crowd']=-on(cotz('GC'),ix,8).clip(-3,3); O['local']=std0(on(wgc(),ix,8)); O['trendf']=std0(on(trendf(G0),ix)); O['flow']=std0(flow5(h,g.close)); O['prem']=std0(h.prem.reindex(ix).clip(-2,2).rolling(5,min_periods=4).mean()); O['night']=std0(night('GLD')); return pd.DataFrame(O)
def sister(f,m):
    ix=Y(f).index; O=macro(ix); O['crowd']=-on(cotz(m),ix,8).clip(-3,3); fu=Y(m+'=F').close; O['trendf']=std0(on(trendf(fu),ix)); O['night']=std0(night(f)); return pd.DataFrame(O)
if __name__=='__main__':
    U=clues(); u=U.mean(axis=1).where(U.notna().sum(axis=1)>=5); pickle.dump((U,u),open('/tmp/facts/pool.pkl','wb')); c=g.close; l=np.log(c); ct=dict(m1=l.diff(),m5=l.diff(5).shift(1),m20=l.diff(20).shift(6)); print('coverage',U.apply(lambda s:str(s.first_valid_index().date())).to_dict(),'links between clues, mean',round(U.corr('spearman').values[np.triu_indices(9,1)].mean(),3))
    def show(n,FF,cols=('m1','m5','m20')):
        r=lambda **k:panel(FF(**k),n=400)[:2]; m,e,q=panel(FF()); a=r(lag=2); z=panel(FF(),cols,n=400); h=r(b='2015-12-31'); k=r(a='2016-01-01'); t=panel(FF(h=20),n=400,months=3); print(f'{n}: {m:+.3f} ({e:.3f}) | day later {a[0]:+.3f} ({a[1]:.3f}) | net of moves {z[0]:+.3f} ({z[1]:.3f}) | to 2015 {h[0]:+.3f} ({h[1]:.3f}) 2016 on {k[0]:+.3f} ({k[1]:.3f}) | 20 days {t[0]:+.3f} ({t[1]:.3f}) | each',q.round(3),flush=True)
    A='2006-01-01'; f=lambda u:(lambda lag=1,h=5,a=A,b=None:[frame(u,c,h,lag,a,b,ct)])
    show('F5 POOL gold',f(u)); 
    for k in U: show('   '+k,f(U[k]))
    V=U.assign(mom=std0(l.diff(252))); show('   shown: with 12-month trend',f(V.mean(axis=1).where(V.notna().sum(axis=1)>=5)))
    S={}
    for F_,m in(('SLV','SI'),('PPLT','PL'),('PALL','PA')): q=sister(F_,m); S[F_]=(q.mean(axis=1).where(q.notna().sum(axis=1)>=4),Y(F_).close)
    def FF(lag=1,h=5,a=A,b=None): return [frame(x,y,h,lag,a,b,dict(m1=np.log(y).diff(),m5=np.log(y).diff(5).shift(1),m20=np.log(y).diff(20).shift(6))) for x,y in S.values()]
    show('   sister metals',FF)
