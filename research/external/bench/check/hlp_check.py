"""HLP vault, own rebuild from the exchange's public vaultDetails record. Outside vehicle; no market MINT trades is read."""
import json,sys,datetime as d
P=dict(json.load(open(sys.argv[1]))['portfolio']); D=lambda t:d.datetime.fromtimestamp(t/1e3,d.timezone.utc)
def chain(k,a0='2000',a1='2100'):
    a,p=P[k]['accountValueHistory'],P[k]['pnlHistory']; n=pk=1.;dd=0;f=l=None;gap=0;when=None
    for i in range(1,len(a)):
        if not(a0<=str(D(a[i-1][0]).date()) and str(D(a[i][0]).date())<=a1): continue
        v0=float(a[i-1][1]); 
        if v0<5e6: continue
        n*=1+(float(p[i][1])-float(p[i-1][1]))/v0; pk=max(pk,n)
        if n/pk-1<dd: dd=n/pk-1;when=D(a[i][0]).date()
        f=f or D(a[i-1][0]); l=D(a[i][0]); gap=max(gap,(a[i][0]-a[i-1][0])/864e5)
    y=(l-f).total_seconds()/86400/365.25
    print(k,f.date(),l.date(),'total %',round(100*(n-1),2),'a year %',round(100*(n**(1/y)-1),1) if y>.5 else '-','fall at least %',round(-100*dd,2),when,'longest gap days',round(gap,1))
chain('allTime');chain('allTime','2024-01-01');chain('allTime','2024-01-01','2025-06-30');chain('allTime','2025-01-01');chain('month');chain('week')
