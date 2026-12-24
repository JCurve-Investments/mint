"""Replays the LIVE code's decide() on history ending 30 Jun 2025, and compares with the published 25.7 / 1.73 / 10.6.
usage: replay_history.py <folder with live.py>   (checkout of claude/project-thread-1hg7pr, research/ideal/forward/v14). Reads no price after 30 June 2025."""
import sys, json, time, urllib.request, datetime as dt, math, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,sys.argv[1]); import live as L, numpy as np
U=dt.timezone.utc; H6=L.H6; END=dt.datetime(2025,7,1,tzinfo=U)
print('rules hash', L.rules_hash())
def cb():
    f='/tmp/mint_cb6.json'
    if os.path.exists(f): return {dt.datetime.fromisoformat(k):v for k,v in json.load(open(f)).items()}
    A=[]; a=dt.datetime(2015,7,20,tzinfo=U)
    while a<END: A.append(a); a+=299*H6
    def one(a):
        e=min(a+298*H6,END-H6); return L.get(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=21600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={e:%Y-%m-%dT%H:%M:%SZ}")
    o={}
    with ThreadPoolExecutor(3) as p:
        for r in p.map(one,A):
            for x in r: o[dt.datetime.fromtimestamp(x[0],U)+H6]=float(x[4])
    json.dump({k.isoformat():v for k,v in o.items()},open(f,'w')); return o
def yh(s):
    r=L.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1388534400&period2={int(END.timestamp())-3600}&interval=1d")["chart"]["result"][0]
    return {(dt.datetime.fromtimestamp(t+r["meta"]["gmtoffset"],U).date()):c for t,c in zip(r["timestamp"],r["indicators"]["quote"][0]["close"]) if c}
b=cb(); g=yh("GC=F"); ir=yh("%5EIRX"); assert max(b)<=END and max(g)<END.date()
t=min(b); last=b[t]; miss=0
while t<=END:
    if t in b: last=b[t]
    else: b[t]=last; miss+=1
    t+=H6
T=sorted(b); print('btc marks',len(T),'filled',miss,'gold sessions',len(g),max(g))
D0=dt.date(2015,8,1); days=[D0+dt.timedelta(i) for i in range((dt.date(2025,6,30)-D0).days+1)]; ix={d:i for i,d in enumerate(days)}; r=np.zeros(len(days)); wb=np.zeros(len(days))
F=float(os.environ.get('FUND','.03'))/365
for h in (0,6,12,18):
    ts=[t for t in T if t.hour==h]; p=[b[t] for t in ts]; held=0.; eq=pk=1.
    for i,t in enumerate(ts):
        if i: eq*=1+held*(p[i]/p[i-1]-1); pk=max(pk,eq)
        c=0.
        if i>=31: _,_,_,held,c=L.decide('btc',L.NEW,p[max(0,i-299):i+1],held,eq,pk)
        if t.date() in ix: r[ix[t.date()]]-=.5*c/4
        for k in range(4):
            s=t+k*H6; e=s+H6
            if e in b and s.date() in ix: r[ix[s.date()]]+=.5/4*(held*(b[e]-b[s])/p[i]-((held-L.CARRY)*F+L.UPKEEP/365)/4)
gd=sorted(g); gp=[g[d] for d in gd]; held=0.; eq=pk=1.; hs=[]
irs=sorted(ir); 
for j,d in enumerate(gd):
    if j>=2: eq*=1+hs[j-2]*(gp[j]/gp[j-1]-1); pk=max(pk,eq)
    c=0.
    if j>=260: _,_,_,held,c=L.decide('gold',L.NEW,gp[j-299 if j>299 else 0:j+1],held,eq,pk,L.calendar({x:g[x] for x in gd[j-259:j+1]}))
    hs.append(held)
    if j>=2 and d in ix: r[ix[d]]+=.5*hs[j-2]*(gp[j]/gp[j-1]-1)
    if d in ix: r[ix[d]]-=.5*c
import bisect
for i,d in enumerate(days):
    j=bisect.bisect_right(gd,d)-1; k=bisect.bisect_right(irs,d)-1; r[i]+=.5*(1-hs[j])*max(ir[irs[k]]/100-.0025,0)/365
for a,z in (('2020-01-01','2025-06-26'),('2015-10-01','2025-06-28')):
    x=r[ix[dt.date.fromisoformat(a)]:ix[dt.date.fromisoformat(z)]+1]; e=np.cumprod(1+x)
    print(a,z,'return %.1f%% sharpe %.2f worst fall %.1f%%'%(100*(e[-1]**(365/len(x))-1),x.mean()/x.std()*365**.5,100*(e/np.maximum.accumulate(np.r_[1,e])[1:]-1).min()))
