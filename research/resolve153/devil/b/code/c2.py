"""C2: DIR-H8 and NEWS-DIR (and DIR-H10's saved book, S6-H3 pooled link) with positions really held in overlapping fifths."""
import sys,json;sys.path.insert(0,'/home/user/mint/research/resolve153');import numpy as np,pandas as pd,res
b=res.b;R='/tmp/e8/raw';D=pd.Timedelta(days=1);END=b.END
def csv(f,c=None):
    a=pd.read_csv(f,index_col=0,parse_dates=True,na_values='.');a=a[~a.index.duplicated(keep='last')].sort_index();a=a[a.index<END];return a.iloc[:,0].dropna() if c is None else a[c].dropna()
def std(x,n,mp):m=x.shift(1).rolling(n,min_periods=mp);return ((x-m.mean())/m.std()).clip(-3,3)
def held(z,r,cost,k,late=0):
    """position = mean of the last k daily target positions, so one k-th is renewed each day"""
    v=(r**2).ewm(halflife=20,min_periods=20).mean()**.5;t=(z.reindex(r.index).ffill(limit=5).clip(-2.5,2.5)*.1/365**.5/v).clip(-1.5,1.5).fillna(0);h=t.rolling(k,min_periods=1).mean().shift(1+late).fillna(0);tr=h.diff().abs().fillna(0);return h*r,h*r-tr*cost,h*r-2*tr*cost,tr
def show(nm,G,idx=lambda s:s):
    g,n,n2=[idx(x) for x in G[:3]];j=res.judge(g,n,n2);print(f"{nm:34s} MINT {j['eq_pp']:+.2f} ({j['se']:.2f}) [{j['lo']:+.2f},{j['hi']:+.2f}] gross {j['gross_pp']:+.2f} x2 {j['x2cost_pp']:+.2f} | alone net {j['own']['sr']:+.2f} ({j['own']['se']:.2f}) link {j['link_with_mint']:+.2f} turnover a year {G[3].mean()*365:.0f}",flush=True);return j
if __name__=='__main__':
    I=f'{R}/r153_info';s=csv(f'{I}/y/GSPC.csv','c');v=csv(f'{I}/VIXCLS.csv');l=np.log;q=pd.concat([l(s/s.shift(5)),l(v/v.shift(5))],axis=1).dropna();z=(-std(q.iloc[:,0],504,125)+std(q.iloc[:,1],504,125))/2
    gl=csv(f'{I}/y/GLD.csv','adj').pct_change().dropna();zz=z.dropna();zz=zz.reindex(gl.index.union(zz.index)).ffill(limit=7).reindex(gl.index);f=lambda x:x.set_axis(x.index+D).reindex(pd.date_range(x.index[0],END-D)).fillna(0)['2015-01-01':]
    for k in (1,3,5,10,20):show(f'DIR-H8 gold, fifths over {k}',held(zz,gl,.0005,k,1),f)
    P={}
    sys.path.insert(0,'/home/user/mint/research/resolve153/teams/info/code')
    for m in ('SI','PL','6J','6S','ZF','ZT'):
        c=csv(f'{I}/y/{m}_F.csv','c');c=c[(c>0)&(c.index.dayofweek<5)];r=l(c).diff().clip(-.25,.25);sd=r.rolling(60,min_periods=30).std().shift(1);r=np.expm1(r.where(r.abs()<8*sd,0).fillna(0));P[m]=(r,.0004)
    x=csv(f'{I}/y/XAU.csv','c').pct_change()['1990':'2003'].dropna();P['shares']=(x,.0005)
    for k in (1,5,10,20):
        O=[]
        for m,(r,c) in P.items():
            z_=z.dropna();z_=z_.reindex(r.index.union(z_.index)).ffill(limit=3).reindex(r.index);g,n,n2,t=held(z_,r,c,k,1);a=z_.first_valid_index();O.append(res.sr(n[a:],261)|dict(g=res.sr(g[a:],261)['sr']))
        print('  havens over',k,'average market net %.2f gross %.2f'%(np.mean([o['sr'] for o in O]),np.mean([o['g'] for o in O])),[round(o['sr'],2) for o in O])
    # NEWS-DIR: daily mean of the calls after the veto, against its own past
    e=pd.read_parquet(f'{R}/r153_news/ev_ai.parquet');e=e[e.ai.notna()];w=np.where(e.alert0,1.,6.908);rb=b.rets().btc.dropna()
    for nm,c in (('NEWS-DIR (with veto)','side'),('raw vote','ai')):
        d=e.made.dt.floor('D');s=(e[c]*w).groupby(d).sum()/pd.Series(w,e.index).groupby(d).sum();n=s.shift(1).rolling(120,min_periods=30);zn=((s-n.mean())/n.std().clip(lower=.2)).clip(-3,3).dropna();r=rb[zn.index[0]:'2025-02-06'];zn=zn.reindex(r.index).fillna(0)
        for k in (1,3,5):show(f'{nm} over {k} days',held(zn,r,.001,k))
    s=pd.read_parquet(f'{R}/r153/DIR-H10.parquet').r;M=b.mint()['best'];s_=s-M.reindex(s.index)
    for L in (30,91,182,365):g=b.gain(M.reindex(s.index),s,L=L,seed=8500020);print('DIR-H10 upper end with blocks of',L,round(g['hi'],2),'and TM-RLS, S6-H8, DIR-H8, HYB1-INTONLY, NEWS-DIR',[round((lambda q:b.gain(M.reindex(q.index),q,L=L,seed=8500020)['hi'])(pd.read_parquet(f'{R}/r153/{c}.parquet').r),2) for c in ('TM-RLS','S6-H8','DIR-H8','HYB1-INTONLY','NEWS-DIR')])
