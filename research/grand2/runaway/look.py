"""The single look. Merges the 12 weeks with the seen tape by contract, runs the frozen rule, keeps only fills inside the 12 weeks."""
from pick2 import line
from eng import *
import eng
WK=pd.to_datetime(['2025-01-20','2025-02-03','2025-02-17','2025-03-03','2025-03-17','2025-03-31','2025-04-14','2025-04-28','2025-05-12','2025-05-26','2025-06-09','2025-06-23'])
def inweeks(t): d=pd.to_datetime(t,unit='us'); w=(d.dt.normalize()-pd.to_timedelta(d.dt.weekday,unit='D')); return w.isin(WK)
def fills(x,D,sh=False,**k):
    f=x.fills(D,sh,**dict(dict(mn=True,look=24),**k)); f=f[~f['cat'].astype(str).isin(['Financials','Crypto'])]
    for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
    f=early(f); f=f[inweeks(f.t.astype('int64'))&(~f.dated|(f.tocut>=-5))].copy(); f['per']='H'; return f
def verdict(z,nm):
    from scipy.stats import t as T
    w=np.minimum(z['size'],100); m,s=se(z.g,np.ones(len(z)),z); mw,sw=se(z.g,w,z); ms,ss=se(z.gs,w,z); k=min(z.day.nunique(),z.event.nunique())
    d=(z.g*w/100).groupby(z.day).sum().sort_values(); return dict(what=nm,fills=len(z),events=z.event.nunique(),days=z.day.nunique(),bid=z.bid.mean(),won=100*z.won.mean(),count_c=m,se=s,p=T.sf(m/s,k-1),size_c=mw,size_se=sw,stress_size_c=ms,stress_se=ss,usd=(z.g*w).sum()/100,usd_stress=(z.gs*w).sum()/100,usd_less5=d.iloc[:-5].sum(),usd300=(z.g*np.minimum(z['size'],300)).sum()/100)
def loadnew():
    import lib,glob
    N='/home/user/w/data/r2/review_r3/'; O=lib.D
    m0=lib.markets(); ND=S+'new/'; os.makedirs(ND+'trades',exist_ok=True)
    os.path.lexists(ND+'markets') or os.symlink(N+'markets',ND+'markets'); os.path.exists(ND+'series.json') or os.symlink(O+'series.json',ND+'series.json')
    for f in sorted(glob.glob(N+'trades/*.parquet')):       # the reviewer's daily files: same tape, column yes instead of p
        g=ND+'trades/'+os.path.basename(f)
        if os.path.exists(g): continue
        q=pd.read_parquet(f).drop_duplicates('id').rename(columns={'yes':'p'})[['ticker','ts','p','n','side','block']]; q['ticker']=q.ticker.astype(str).astype('category'); q['ts']=pd.to_datetime(q.ts,utc=True); q.to_parquet(g)
    lib.D=ND
    try: m1=lib.markets()
    finally: lib.D=O
    M=pd.concat([m0,m1]).drop_duplicates('ticker').reset_index(drop=True); assert M.close.max()<pd.Timestamp('2025-07-01',tz='UTC')
    a=lib.trades('2024-11-25','2025-06-30',M); lib.D=ND
    b=lib.trades('2025-01-01','2025-06-30',M); lib.D=O
    print('seen trades from December 2024',len(a),'new',len(b),'new weeks:',sorted(b.ts.dt.date.astype(str).unique())[:3],'days',b.ts.dt.date.nunique()); assert inweeks(b.ts.dt.tz_localize(None)).all()
    for c in('ticker','event','cat','series'): a[c]=a[c].astype(str);b[c]=b[c].astype(str)
    t=pd.concat([a,b],ignore_index=True); t=t.drop_duplicates(['ticker','ts','n','yes','c']) if False else t; return t[~t['cat'].isin(['Financials','Crypto'])]
if __name__=='__main__':
    A,C=build(loadnew()); np.savez(S+'arr_look.npz',**A); C.to_parquet(S+'con_look.parquet'); x=Data('look'); f=fills(x,40); R=[]
    N=f[(f.Y==0)&f.dated]; N.to_parquet(S+'look_fills.parquet'); R.append(verdict(N,'RULE N')); print(R[0])
    R.append(verdict(N[N['last']-N.beyond<=50],'(a) prints over 50 from the last price void'))
    from sib import sibs
    k,mv,mvt=sibs(N,x,0).T; R+= [verdict(N[(mv==0)],'(b) guard: siblings still or none'),verdict(N[mv>0],'(b) what the guard drops')]
    R+=[verdict(f[(f.Y==0)&~f.dated],'(c) NO, no day in the name'),verdict(f[(f.Y==1)&f.dated],'(d) YES, day in the name')]
    z=N.copy(); z['gs']+=z.gm-z.g; z['g']=z.gm; R.append(verdict(z,'(e) leaving by an offer at the fair price'))
    for D in(30,50): q=fills(x,D); R.append(verdict(q[(q.Y==0)&q.dated],f'(f) {D} cents under'))
    R=pd.DataFrame(R); R.to_csv(H+'/out/look.csv',index=False,float_format='%.4f'); pd.set_option('display.width',260,'display.max_columns',30); print(R.round(2).to_string(index=False))
    print(table(N,'cat',minn=10).round(1).to_string(index=False)); N=N.assign(wk=(N.fdate-pd.to_timedelta(N.fdate.dt.weekday,unit='D')).astype(str)); print(table(N,'wk',minn=1).round(1).to_string(index=False)); e=N.assign(u=N.g*np.minimum(N['size'],100)/100).groupby('event',observed=True).u.sum().sort_values(); print(e.head(3),e.tail(3))
