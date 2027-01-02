"""Yahoo daily bars for fresh names (all years) and for the old panel's names before 1985. Asked only to 30 June 2025, cut on arrival. Prints dates and counts only, never prices."""
import json,subprocess,sys,time,os,datetime as dt,zoneinfo,urllib.parse
sys.path[:0]=['/home/user/mint/research/solve/learner']; sys.dont_write_bytecode=True
import names
O='/tmp/solve_lrn/y/'; P2=int(dt.datetime(2025,7,1,tzinfo=dt.timezone.utc).timestamp()); P85=int(dt.datetime(1985,1,1,tzinfo=dt.timezone.utc).timestamp()); P1=-1325635200
import pandas as pd
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m']); a=y.groupby('m',observed=True).date.min(); early=[m for m in a.index if str(a[m])[:4]=='1985' and m not in('^VIX','^IRX','DX-Y.NYB')]
o=names.old(); J=[(s,P2,'') for s in names.KIND if s not in o]+[(s,P85,'_pre') for s in early]; print(len(J),'to get',flush=True)
for s,p2,t in J:
    f=O+s.replace('^','_').replace('=','_').replace('&','_')+t+'.csv'
    if os.path.exists(f): continue
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={P1}&period2={p2}&interval=1d'; j=None
    for k in range(3):
        r=subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
        try: j=json.loads(r)['chart']['result'][0]; break
        except Exception: 
            j=None
            if 'Not Found' in r or "doesn't exist" in r: break
            time.sleep(4+6*k)
    if not j or 'timestamp' not in j: print(s,t,'NONE',r[:80].replace('\n',' '),flush=True); open(f,'w').write('date,open,high,low,close,adj,vol\n'); continue
    q=j['indicators']['quote'][0]; ad=j['indicators'].get('adjclose',[{}])[0].get('adjclose') or q['close']; z=zoneinfo.ZoneInfo(j['meta']['exchangeTimezoneName']); lim=dt.date(1985,1,1) if t else dt.date(2025,7,1); E=dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)
    L=[f'{(E+dt.timedelta(seconds=i)).astimezone(z).date()},{o_},{h},{l},{c},{x},{v}' for i,o_,h,l,c,x,v in zip(j['timestamp'],q['open'],q['high'],q['low'],q['close'],ad,q['volume']) if c is not None and (E+dt.timedelta(seconds=i)).astimezone(z).date()<lim]
    open(f,'w').write('date,open,high,low,close,adj,vol\n'+'\n'.join(L)+'\n'); print(s,t,len(L),L[0][:10] if L else '',L[-1][:10] if L else '',flush=True); time.sleep(.25)
