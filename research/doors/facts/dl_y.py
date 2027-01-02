"""Yahoo daily bars, asked only up to 30 June 2025 (New York) and cut on arrival. close (split-adjusted), adj, dividends."""
import json,subprocess,sys,time,os,datetime as dt
O='/tmp/facts/y/'; P2=int(dt.datetime(2025,7,1,tzinfo=dt.timezone.utc).timestamp())
S=sys.argv[1:] or '''GLD IAU SGOL PHYS SLV SIVR PSLV CEF SPPP PPLT PALL GLTR PLTM FXE FXB FXY FXA FXC FXF FXS USO BNO SPY QQQ DIA EWG EWU EWQ EWA EWJ EWH FEZ
1540.T 1326.T 1328.T 1542.T 1541.T 1543.T 518880.SS 159934.SZ GOLDBEES.NS HDFCGOLD.NS GLDTR.IS GMSTR.IS 4GLD.DE SGLN.L PHAU.L PHAG.L GOLD.AX PMGOLD.AX ETPMAG.AX 2840.HK GLD.JO 411060.KS 132030.KS MNT.TO
INR=X CNY=X TRY=X KRW=X ZAR=X HKD=X GC=F SI=F PL=F PA=F HG=F DX-Y.NYB ^VIX ^GVZ UUP BZ=F CL=F'''.split()
for s in S:
    f=O+s.replace('^','_').replace('=','_')+'.csv'
    if os.path.exists(f): continue
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s.replace("^","%5E").replace("=","%3D")}?period1=0&period2={P2}&interval=1d&events=div%2Csplit'
    for k in range(4):
        r=subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
        try: j=json.loads(r)['chart']['result'][0]; break
        except Exception as e: j=None; time.sleep(3+5*k)
    if not j or 'timestamp' not in j: print(s,'FAIL',r[:120],flush=True); continue
    m=j['meta']; off=m['gmtoffset']; q=j['indicators']['quote'][0]; a=j['indicators'].get('adjclose',[{}])[0].get('adjclose') or q['close']; dv={int(k):v['amount'] for k,v in j.get('events',{}).get('dividends',{}).items()}; sp=j.get('events',{}).get('splits',{})
    import zoneinfo; z=zoneinfo.ZoneInfo(m['exchangeTimezoneName']); n=0
    dd={dt.datetime.fromtimestamp(k,z).date():v for k,v in dv.items()}
    with open(f,'w') as h:
        h.write('date,open,close,adj,vol,div\n')
        for t,o,c,x,v in zip(j['timestamp'],q['open'],q['close'],a,q['volume']):
            d=dt.datetime.fromtimestamp(t,z).date()
            if c is None or d>=dt.date(2025,7,1): continue
            h.write(f'{d},{o},{c},{x},{v},{dd.get(d,0)}\n'); n+=1
            if n==1: d0=d
    print(s,n,d0,m['exchangeTimezoneName'],m.get('currency'),'div',len(dv),'splits',[(str(dt.datetime.fromtimestamp(int(k),z).date()),v['splitRatio']) for k,v in sp.items()],flush=True); time.sleep(.6)
