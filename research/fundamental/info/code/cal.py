"""C1 auctions, C3 Fed weeks, E1-E6, controls. Run from /tmp/work/info."""
import sys,json,os
import numpy as np,pandas as pd
sys.path.insert(0,'/home/user/mint/research/resolve153'); import res; b=res.b
R='/tmp/e8/raw'; OUT='/home/user/mint/research/fundamental/info/results_cal.json'; END=pd.Timestamp('2025-07-01'); O={}
def rd(f,c): x=pd.read_csv(f,index_col=0,parse_dates=True); x.index=x.index.normalize(); x=x[~x.index.duplicated()]; return x[x.index<END][c]
rfa=pd.read_csv(f'{R}/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; rfa=pd.to_numeric(rfa,errors='coerce').ffill()/100
def ex(p):
    """session returns above T-bills"""
    r=p.pct_change(); d=pd.Series(p.index,p.index).diff().dt.days; return (r-(rfa.reindex(p.index,method='ffill').shift(1)*d/360)).iloc[1:].dropna()
A=pd.read_csv(f'{R}/fund1_info/hf/auctions.csv',low_memory=False); A=A[A.security_type.isin(['Note','Bond'])&(A.inflation_index_security!='Yes')&(A.floating_rate!='Yes')]; A['d']=pd.to_datetime(A.auction_date)
def dates(t): return sorted(A[A.original_security_term==t].d.unique())
def loc(ix,ds): i=ix.searchsorted(pd.DatetimeIndex(ds)); return np.array([k for k,d in zip(i,ds) if k<len(ix) and ix[0]<=d])
def pos(ix,a,pre=5,post=5,late=0):
    h=np.zeros(len(ix))
    for k in a:
        for j in range(k-pre+1+late,k+1+late):
            if 0<=j<len(h): h[j]=-1
        for j in range(k+1+late,k+post+1+late):
            if 0<=j<len(h): h[j]=1
    return h
def size(r,cap=4): v=r.rolling(60,min_periods=40).std().shift(2); return (.10/252**.5/v).clip(upper=cap)
def book(h,r,cost,scale=True):
    w=(pd.Series(h,r.index)*(size(r) if scale else 1)).fillna(0) if scale else pd.Series(h,r.index)
    if scale: # hold the size fixed inside a leg, so it is not traded daily
        s=np.sign(w); g=(s!=s.shift()).cumsum(); w=w.groupby(g).transform('first')
    g=w*r; t=w.diff().abs().fillna(w.abs()); return g,g-t*cost,g-2*t*cost
def comb(L): return [sum(x[i] for x in L)/len(L) for i in range(3)]
def show(g,n,n2,a,z,ppy=252):
    f=lambda x:res.sr(x[a:z],ppy); x=n[a:z]; k={i:round(v,3) for i,v in f(n).items()}; k['gross_sr']=round(f(g)['sr'],3); k['x2_sr']=round(f(n2)['sr'],3); k['pct_year']=round(x.mean()*ppy*100,2); k['se_pct']=round(k['se']*x.std()*ppy**.5*100,2); return k
IEF,TLT,IEI=[ex(rd(f'{R}/early/y_{s}.csv','adj')) for s in('IEF','TLT','IEI')]
def c1(pre=5,post=5,late=0,shift=None,plant=0.,mats=(('10-Year',IEF),('30-Year',TLT))):
    L=[]
    for t,r in mats:
        a=loc(r.index,dates(t)); a=a if shift is None else np.clip(a+shift,0,len(r)-1); h=pos(r.index,a,pre,post,late); q=r+plant*h if plant else r; L.append(book(h,q,.0005))
    return comb(L)
def cal_days(x): # session returns to calendar days for MINT
    return x.reindex(pd.date_range(x.index[0],x.index[-1])).fillna(0)
def money(g,n,n2,late): 
    j=res.judge(*[cal_days(x) for x in(g,n,n2,late)]); a=j.pop('account'); return j,a
W1=('2009-01-01','2025-06-30'); B=c1(); O['C1']=show(*B,*W1); print('C1',O['C1'])
O['C1_event']={}
for t,r in(('10-Year',IEF),('30-Year',TLT)):
    a=loc(r.index,dates(t)); a=a[(r.index[a]>=W1[0])&(a+5<len(r))]; bf=np.array([-r.values[k-4:k+1].sum() for k in a]); af=np.array([r.values[k+1:k+6].sum() for k in a]); 
    O['C1_event'][t]=dict(n=len(a),before_pct=100*bf.mean(),before_se=100*bf.std()/len(a)**.5,after_pct=100*af.mean(),after_se=100*af.std()/len(a)**.5,cycle_pct=100*(af+bf).mean(),cycle_se=100*(af+bf).std()/len(a)**.5,cost_pct=.20)
print(O['C1_event'])
O['C1_neighbours']={n:show(*c1(**k),*W1) for n,k in{'3+3':dict(pre=3,post=3),'10+5':dict(pre=10),'5+10':dict(post=10),'before only':dict(post=0),'after only':dict(pre=0),'one day late':dict(late=1)}.items()}
O['C1_parts']={'10y':show(*c1(mats=(('10-Year',IEF),)),*W1),'30y':show(*c1(mats=(('30-Year',TLT),)),*W1),'2009-2016':show(*B,'2009-01-01','2016-12-31'),'2017-2025':show(*B,'2017-01-01','2025-06-30')}
O['E1_2002_08']=show(*B,'2002-10-01','2008-12-31')
O['C1_money'],ac=money(*B,c1(late=1)[1]); pd.DataFrame({'r':ac}).to_parquet(f'{R}/fund1_info/C1.parquet')
# E4 month-end maturities
O['E4']=show(*c1(mats=(('5-Year',IEI),('7-Year',IEF))),'2009-01-01','2025-06-30')
# E2 gold, bitcoin on the same dates
p=b.rets(); gd=p.gold; gd=gd[(gd!=0)&(gd.index.dayofweek<5)]; bt=p.btc
gx=gd-(rfa.reindex(gd.index,method='ffill')/252); O['E2_gold']=show(*comb([book(pos(gx.index,loc(gx.index,dates(t))),gx,.0005) for t in('10-Year','30-Year')]),'2009-01-01','2025-06-30')
bx=(1+bt).groupby(IEF.index[np.minimum(IEF.index.searchsorted(bt.index),len(IEF)-1)]).prod()-1; O['E2_btc']=show(*comb([book(pos(bx.index,loc(bx.index,dates(t))),bx,.0010) for t in('10-Year','30-Year')]),'2015-01-01','2025-06-30')
# E3 dealer share
A['ds']=pd.to_numeric(A.primary_dealer_accepted,errors='coerce')/pd.to_numeric(A.comp_accepted,errors='coerce'); E=[]
for t,g in A[A.original_security_term.isin(['5-Year','7-Year','10-Year','30-Year'])].sort_values('d').groupby('original_security_term'):
    r={'5-Year':IEI,'7-Year':IEF,'10-Year':IEF,'30-Year':TLT}[t]; g=g[g.ds.notna()&(g.ds>0)]; z=(g.ds-g.ds.rolling(12).mean().shift(1))/g.ds.rolling(12).std().shift(1); a=r.index.searchsorted(g.d); s=(r/size(r).pow(-1)).values
    for k,x,d in zip(a,z,g.d):
        if np.isfinite(x) and k+10<len(r): E.append((d,t,x,np.nansum(s[k+1:k+6]),np.nansum(s[k+1:k+11])))
E=pd.DataFrame(E,columns='d t z r5 r10'.split()).sort_values('d'); O['E3']={'n':len(E)}|{c:b.link(E.z,E[c],L=12) for c in('r5','r10')}|{'first':str(E.d.min())[:10]}
# C3 Fed weeks
F=pd.read_csv('/home/user/wt/ll06yn/research/timemachine/data/store/e_fomc_release.csv.gz'); F=pd.to_datetime(F.t.str[:10]); F=sorted(set(F[F<END])|{pd.Timestamp('2020-03-18')})  # the scheduled March 2020 meeting, replaced by an emergency one
def even(ix,weeks=(0,2,4,6),mv=0,shift=0):
    a=loc(ix,F)+mv+shift; d=np.full(len(ix),999)
    for k in a:
        for j in range(max(k-1,0),min(k+45,len(ix))): d[j]=j-k
    e=np.zeros(len(ix),bool)
    for w in weeks: e|=(d>=5*w-1)&(d<=5*w+3)
    return e,d
def y(m,B={}):
    if not B: B['x']=pd.read_parquet(f'{R}/tech1/yahoo.parquet',columns=['date','m','c','adj'],filters=[('kind','in',['bench','other'])])
    q=B['x']; q=q[(q.m==m)&(pd.to_datetime(q.date)<END)]; return pd.Series(q.c.values.astype(float),pd.to_datetime(q.date.values)).dropna()
SP=ex(y('^GSPC')); 
def c3(r=SP,late=0,plant=0.,odd=True,**k):
    e,_=even(r.index,**k); h=np.where(e,1.,-1. if odd else 0.)*1.
    if late: h=np.r_[h[:1],h[:-1]]
    return book(h,r+plant*h if plant else r,.0003,scale=False)
W3=('2017-01-01','2025-06-30'); T=c3(); O['C3']=show(*T,*W3); print('C3',O['C3'])
O['C3_neighbours']={n:show(*c3(**k),*W3) for n,k in{'dates +1':dict(mv=1),'dates -1':dict(mv=-1),'even without week 0':dict(weeks=(2,4,6)),'only week 0':dict(weeks=(0,)),'only week 2':dict(weeks=(2,)),'only week 4':dict(weeks=(4,)),'only week 6':dict(weeks=(6,)),'long only even':dict(odd=False),'one day late':dict(late=1)}.items()}
O['C3_paper_years']=show(*T,'1994-01-01','2016-12-31') if F[0].year<=1994 else show(*T,'2000-09-01','2016-12-31')|{'note':'dates from Aug 2000'}
O['C3_money'],ac=money(*T,c3(late=1)[1]); pd.DataFrame({'r':ac}).to_parquet(f'{R}/fund1_info/C3.parquet')
FI=['^FTSE','^GDAXI','^FCHI','^SSMI','^AEX','^IBEX','^N225','^HSI','^AXJO','^KS11','^GSPTSE','^BVSP']; fr={m:ex(y(m)) for m in FI}
O['E6']={m:show(*c3(r),*W3) for m,r in fr.items()}; al=pd.concat({m:c3(r)[1] for m,r in fr.items()},axis=1).mean(axis=1); O['E6']['all together']=res.sr(al[W3[0]:],252)
# E5 credit spread
S=pd.to_numeric(rd(f'{R}/fund1_info/BAA10Y.csv','BAA10Y'),errors='coerce').dropna(); z=((S-S.rolling(2520,min_periods=1000).mean())/S.rolling(2520,min_periods=1000).std()); O['E5']={}
fr={'^GSPC':SP}|fr; N={}
for m,r in fr.items():
    f=r.rolling(63).sum().shift(-64); x=pd.DataFrame({'z':z.reindex(r.index,method='ffill'),'f':f}).dropna()[::21]; O['E5'][m]=b.link(x.z,x.f,L=12)
# controls: false calendars, planted edge
def control(run,win,vol,N=300,seed=1):
    g=np.random.default_rng(seed); o={}
    base=[]; 
    for i in range(N): base.append(run(int(g.integers(0,1000)),0.)[1][win[0]:win[1]])
    s0=np.array([x.mean()/x.std()*252**.5 for x in base]); Y=len(base[0])/252; se=float(s0.std())
    o['false_calendars']=dict(mean=float(s0.mean()),spread=se,found=float((s0*Y**.5>1.645).mean()))
    for S in(.5,1.,1.5):
        hit=[];
        for i,x in enumerate(base):  # edge added on active days, sized so that the average false calendar ends at net Sharpe S
            act=x!=0; q=x+np.where(act,(S-s0.mean())*x.std()/252**.5/act.mean(),0); hit.append(q.mean()/q.std()*len(q)**.5>1.645)
        o[f'planted_{S}']=float(np.mean(hit))
    return o,s0
_g=np.random.default_rng(11)
def c1rand():
    L=[]
    for t,r in(('10-Year',IEF),('30-Year',TLT)):
        a=loc(r.index,dates(t)); L.append(book(pos(r.index,a+_g.integers(-10,11,len(a))),r,.0005))
    return comb(L)
O['C1_controls'],s=control(lambda k,p:c1rand(),W1,None); O['C1_controls']['beats_share_of_false']=float((O['C1']['sr']>s).mean())
def c3rand():
    e,_=even(SP.index); g=np.roll(e,int(_g.integers(3,len(e)-3))); return book(np.where(g,1.,-1.),SP,.0003,scale=False)
O['C3_controls'],s=control(lambda k,p:c3rand(),W3,None); O['C3_controls']['beats_share_of_false']=float((O['C3']['sr']>s).mean())
json.dump(b.clean(O),open(OUT,'w'),indent=1)
for k,v in O.items(): print(k,json.dumps(b.clean(v))[:1500])
