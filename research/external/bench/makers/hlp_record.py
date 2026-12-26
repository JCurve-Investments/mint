import json,datetime as d,csv
j=json.load(open('/tmp/ext/makers/hlp.json'))
v=dict(j['portfolio'])['allTime'];a=v['accountValueHistory'];p=v['pnlHistory']
D=lambda t:d.datetime.fromtimestamp(t/1000,d.timezone.utc)
rows=[];nav=1;yr={};peak=1;mdd=0;rets=[]
for i in range(1,len(a)):
    v0,v1=float(a[i-1][1]),float(a[i][1]);dp=float(p[i][1])-float(p[i-1][1])
    if v0<5e6: continue            # start once vault above 5m
    base=(v0+(v1-dp))/2            # modified Dietz, flows mid period
    r=dp/base;lo,hi=sorted([dp/v0,dp/(v1-dp)])
    nav*=1+r;y=D(a[i][0]).year;yr[y]=yr.get(y,1)*(1+r);peak=max(peak,nav);dd=nav/peak-1;mdd=min(mdd,dd)
    rets.append(r);rows.append([D(a[i-1][0]).date(),D(a[i][0]).date(),round(v0/1e6,1),round(dp/1e6,2),round(100*r,2),round(100*dd,2)])
import statistics as s
T=(rows[-1][1]-rows[0][0]).days/365.25
print('start',rows[0][0],'yrs',round(T,2),'cagr',round(nav**(1/T)-1,4),'mdd',round(mdd,4),'neg',sum(r<0 for r in rets),len(rets))
print({k:round(x-1,4) for k,x in yr.items()})
print('ann sharpe-ish (no cash)',round(s.mean(rets)/s.stdev(rets)*(len(rets)/T)**.5,2))
print(sorted(rows,key=lambda r:r[4])[:6]);print(sorted(rows,key=lambda r:-r[4])[:6])
# since 2024-06 and without Oct 2025 and Jan-Feb 2026
for st in ('2024-01-01','2024-06-01','2025-01-01'):
    n=1;m=1;pk=1;dd=0
    for r in rows:
        if str(r[0])>=st[:8]+'01':
            n*=1+r[4]/100;pk=max(pk,n);dd=min(dd,n/pk-1)
            if r[4]<5:m*=1+r[4]/100
    t=(rows[-1][1]-d.date.fromisoformat(st)).days/365.25
    print(st,'cagr',round(n**(1/t)-1,4),'dd',round(dd,4),'ex >5% fortnights',round(m**(1/t)-1,4))
import sys
w=csv.writer(open(sys.argv[1],'w'));w.writerow('from,to,vault_musd_start,profit_musd,return_pct,fall_from_peak_pct'.split(','));w.writerows(rows)
# record to the last point before 1 July 2025 only, and bounds on the choice of base
for name,f in (('mid',lambda v0,v1,dp:(v0+v1-dp)/2),('larger base',lambda v0,v1,dp:max(v0,v1-dp)),('smaller base',lambda v0,v1,dp:min(v0,v1-dp))):
    for lo,hi in (('2024-01-10','2025-06-30'),('2024-01-10','2026-12-31')):
        n=1;pk=1;dd=0;k=0;d0=None
        for i in range(1,len(a)):
            s,e=D(a[i-1][0]).date(),D(a[i][0]).date()
            if str(s)<lo or str(e)>hi: continue
            d0=d0 or s;d1=e;v0,v1=float(a[i-1][1]),float(a[i][1]);dp=float(p[i][1])-float(p[i-1][1])
            n*=1+dp/f(v0,v1,dp);pk=max(pk,n);dd=min(dd,n/pk-1);k+=1
        t=(d1-d0).days/365.25;print(name,d0,d1,'a year',round(n**(1/t)-1,3),'fall at least',round(dd,4),'points',k)
