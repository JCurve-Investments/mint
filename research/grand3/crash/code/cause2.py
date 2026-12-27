"""Rival explanations with contract premium, taker sales, open interest, real liquidations, book lost. usage: cause2.py b|o"""
from port import *
import warnings;warnings.filterwarnings('ignore')
k=sys.argv[1];R=pd.read_parquet(R3+f'fs_{k}.parquet').rename(columns={'b5_x':'b5bk','b1_x':'b1bk','b5_y':'b5','b1_y':'b1'});e=R[(R.model=='E')&(R['size']==1000)].drop_duplicates(['sym','ts']).reset_index(drop=True);e['d']=e.ts//86400000
c=(np.where(e.taker>0,.0025,.001)+.001) if k=='b' else (np.where(e.taker>0,.0005,.0002)+.0005);e['net']=e.px/e.e-1-c;e['neth']=e.net-e.btc-.0012;e['alpha']=e.net-1.4*e.btc        # beta from cause1
e=e[e.net.notna()].reset_index(drop=True)
A=pd.read_parquet(D3+'aux.parquet');Pm={s:(g.ms.values,g.v.values.astype(float)) for s,g in A[A.w=='prem'].sort_values('ms').groupby('sym')};Oi={s:(g.ms.values,g.v.values.astype(float)) for s,g in A[A.w=='oi'].sort_values('ms').groupby('sym')}
def at(T,s,t,age):
    if s not in T: return np.nan
    m,v=T[s];i=np.searchsorted(m,t,side='right')-1;return v[i] if i>=0 and t-m[i]<=age else np.nan
t=e.ts.values
e['prem']=[at(Pm,s,x-120000,180000) for s,x in zip(e.sym,t)];e['oi60']=[at(Oi,s,x-300000,900000)/at(Oi,s,x-3900000,900000)-1 for s,x in zip(e.sym,t)];e['oi_in']=[at(Oi,s,x+600000,900000)/at(Oi,s,x-300000,900000)-1 for s,x in zip(e.sym,t)]
Lq=pd.read_parquet(D3+'liq.parquet').sort_values('ms');S=Lq[Lq.side=='SELL'];ms,cu=S.ms.values,np.r_[0,np.cumsum(S.usd.values)];q=lambda a,b:cu[np.searchsorted(ms,b)]-cu[np.searchsorted(ms,a)]
in_=(e.ts>=pd.Timestamp('2023-06-25').value//10**6)&(e.ts<pd.Timestamp('2024-10-15').value//10**6);e['liq15']=np.where(in_,np.log10(1+np.array([q(x-960000,x-60000) for x in t])),np.nan);e['liqmin']=np.where(in_,np.log10(1+np.array([q(x,x+60000) for x in t])),np.nan)
bl=[]
import glob
for s,x,bk in zip(e.sym,e.ts,e.b5bk):
    if not np.isfinite(bk): bl.append(np.nan);continue
    f=D3+f"dp/{k}_{s}_{pd.Timestamp(x,unit='ms').date()}.parquet";z=pd.read_parquet(f);z=z[(z.pc==-5)&(z.ms<x-1500000)&(z.ms>x-4800000)].usd;bl.append(bk/z.median()-1 if len(z)>3 else np.nan)
e['booklost']=bl;e['impact']=np.log10((-e.own15).clip(lower=1e-4)/(e.usd15.clip(lower=1)/e.qv24.clip(lower=1)));e['speed']=e.own5;e['bkrel']=np.log10(e.b5bk/e.qv24);e['bookin']=e.b5in/e.b5bk-1;e['sellusd']=np.log10((e.usd15*e.sell15/e.qv24).clip(lower=1e-6))
V=[('prem','contract premium (low = discount)','force'),('sell15','taker sales share, 15 min','force'),('sellusd','dollars sold 15 min / day volume','force'),('oi60','open interest change, 60 min before','force'),('liq15','real liquidations 15 min before (log $)','force'),('booklost','book within 5% against an hour before','maker'),('impact','price move per dollar traded','maker'),('bkrel','book / day volume','maker'),('br','breadth','market'),('btc60','Bitcoin 60 min','market'),('med15','median coin 15 min','market'),('own15','own fall 15 min','shock'),('own60','own fall 60 min','shock'),('vol','own volatility, day','shock'),('age','minutes since gate opened','shock'),('own1440','own fall, day','shock')]
D=[('oi_in','open interest change through the crash'),('liqmin','liquidations in the fill minute'),('bookin','book left during the minute'),('sellmin','taker sales share in the minute')]
O={};print(k,'orders',len(e),'mean net',round(100*e.net.mean(),2));print(f"{'measure known before':44s} n   days | low third, high third: net% | hedged | slope low to high rank: net (se), hedged (se), less 1.4 Bitcoin (se), within days (se)")
def slope(q,v,y,within=False):
    z=(q[v].rank(pct=True)-.5).values;yy=q[y].values
    if within: g=q.groupby('d');yy=yy-g[y].transform('mean').values;z=z-pd.Series(z).groupby(q.d.values).transform('mean').values;return cl(yy,z[:,None],q.d)
    b,s=cl(yy,np.c_[np.ones(len(q)),z],q.d);return b[1:],s[1:]
for v,n,g in V+[(a,b,'during') for a,b in D]:
    q=e.dropna(subset=[v]);
    if len(q)<100: continue
    r=q[v].rank(pct=True);L,H=r<=1/3,r>2/3;w=[slope(q,v,'net'),slope(q,v,'neth'),slope(q,v,'alpha'),slope(q,v,'net',True)];O[v]=dict(n=len(q),low=100*q.net[L].mean(),high=100*q.net[H].mean(),slopes=[(100*b[0],100*s[0]) for b,s in w]);print(f"{g:7s}{n:44s} {len(q):4d} {q.d.nunique():3d} | {100*q.net[L].mean():.2f} {100*q.net[H].mean():.2f} | {100*q.neth[L].mean():.2f} {100*q.neth[H].mean():.2f} | "+'  '.join(f'{100*b[0]:5.2f} ({100*s[0]:.2f})' for b,s in w))
# all rivals together, one measure for each
for lab,vv in(('2020 on',['prem','sell15','impact','btc60','own60','vol','age']),('2023 on',['prem','sell15','oi60','booklost','btc60','own60','vol','age']),('with liquidations',['prem','liq15','booklost','btc60','own60','age'])):
    q=e.dropna(subset=vv)
    if len(q)<200: continue
    X=q[vv].rank(pct=True)-.5
    for y in('net','neth'): b,s=cl(q[y],np.c_[np.ones(len(q)),X],q.d);print(lab,y,len(q),{v:f'{100*b[i+1]:.2f} ({100*s[i+1]:.2f})' for i,v in enumerate(vv)})
# lone fall or market fall; coins that later died
last=pd.read_parquet(DD+'spot1d.parquet').groupby('sym').m.max();e['dead']=[last.get(s,'2025-06')<'2025-06' for s in e.sym];print('coins that left Binance before June 2025: net',round(100*e.net[e.dead].mean(),2),len(e[e.dead]),'others',round(100*e.net[~e.dead].mean(),2))
b,s=cl(e.net,np.c_[np.ones(len(e)),e.btc],e.d);print('net on Bitcoin over the same hold: alpha',(100*b[0]).round(2),(100*s[0]).round(2),'beta',b[1].round(2),s[1].round(2))
e.drop(columns=['model']).to_parquet(R3+f'cause_{k}.parquet');json.dump(O,open(O3+f'cause_{k}.json','w'),indent=1,default=float)
