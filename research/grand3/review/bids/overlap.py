"""Take out subjects that Kalshi also lists; other cuts by what a fill was; tests of size of the claim."""
import pandas as pd,numpy as np,json
from poly import *
m,t=load();f=pd.read_parquet(RUN+'f.parquet');q=(f.question+' '+f.event).str.lower();R=[]
K=dict(nyc=q.str.contains('temperature')&q.str.contains('nyc|new york'),say=q.str.contains(r'\bsay|mention'),approval=q.str.contains('approval|favorab|polling|538|silver'),orders=q.str.contains('executive order|tariff'),fed=q.str.contains(r'\bfed\b|powell|rate cut'),ai=q.str.contains('ai model|gpt|openai|llm'),sport=q.str.contains(r'epl-|ucl|euro-|\bvs\.?\b|\bwin on\b|nba|nfl|mlb'),tweets=q.str.contains('tweet|post'),elec=q.str.contains('election|primary|nominee|drop out|electoral'))
for k,v in K.items(): line('only '+k,f[v],R)
x=np.logical_or.reduce(list(K.values()));line('SUBJECT ALSO ON KALSHI (wide)',f[x],R);line('NOT ON KALSHI',f[~x],R);lon=q.str.contains('temperature')&~K['nyc'];line('London and Dubai temperature',f[lon],R);line('not on Kalshi, no temperature',f[~x&~lon],R);line('no temperature at all',f[~q.str.contains('temperature')],R)
line('New York temperature left out only',f[~K['nyc']],R)
yr=f[f.t0>=1719792000];line('year to June 2025',yr,R);line('year, not on Kalshi',yr[~x[yr.index]],R)
# result by day cluster and event cluster separately; block bootstrap of dollars
for l,g in(('event',f.event),('named day',f.day),('month',f.day.str[:7])): print(l,[round(z,2) for z in se(f.pnl.values,np.ones(len(f)),g)],[round(z,2) for z in se(f.pnl.values,np.minimum(1000,.5*f.v0.values),g)],g.nunique())
# later buying inside the hour: same order goes on (tx), other tx
s=np.minimum(1e9,f.vh-f.v0);print('later volume',s.sum(),'loses',se(f.pnl.values,s.values,f.event));print('first second volume',f.v0.sum(),se(f.pnl.values,f.v0.values,f.event),'first tx',f.vt.sum(),se(f.pnl.values,f.vt.values,f.event))
z=f[(f.vh-f.v0)>0];print('hours with later volume',len(z),'of',len(f),'their first-second result',se(z.pnl.values,z.v0.values,z.event),'by count',st(z));z=f[(f.vh-f.v0)<=0];print('without',st(z),se(z.pnl.values,z.v0.values,z.event))
for a,b in((0,20),(20,100),(100,500),(500,2000),(2000,1e9)):
    z=f[(f.v0>a)&(f.v0<=b)];line(f'first volume {a} to {b:.0f}',z,R)
# timing of leaving the bid: share of B2 gain if we get out only after 2,5,10,60 s
T=t.ts.values.astype('datetime64[s]').astype('i8')
def upto(sec):
    o=[]
    for i,g0,t0,H,b in zip(f.ix.astype(int),f.g,f.t0,f.h,f.bid):
        j=i;v=0.
        while j<len(t) and gg[j]==g0 and T[j]<=t0+sec and T[j]<H+3600:
            if up[j] and p[j]>100-b+1e-9: v+=n[j]
            j+=1
        o.append(v)
    return np.array(o)
gg=t.g.values;up=t.up.values;p=t.yes.values;n=t.n.values
for s in(0,2,4,10,30,60,300): v=upto(s);print('out after',s,'s:',st(f,np.minimum(100,.5*v)),st(f,np.minimum(1000,.5*v)))
json.dump(R,open('out/overlap.json','w'),indent=1,default=float)
