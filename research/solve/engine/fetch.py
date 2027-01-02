"""Yahoo daily bars, asked only to 30 June 2025 and cut on arrival. Prints dates and counts, never prices."""
import json,subprocess,sys,time,os,datetime as dt,zoneinfo,urllib.parse
def get(names,O):
    os.makedirs(O,exist_ok=True); P2=int(dt.datetime(2025,7,1,tzinfo=dt.timezone.utc).timestamp()); E=dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)
    for s in names:
        f=O+s.replace('^','_').replace('=','_')+'.csv'
        if os.path.exists(f): continue
        u=f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=0&period2={P2}&interval=1d'; j=None
        for k in range(3):
            r=subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
            try: j=json.loads(r)['chart']['result'][0]; break
            except Exception:
                j=None
                if 'Not Found' in r or "doesn't exist" in r: break
                time.sleep(4+6*k)
        if not j or 'timestamp' not in j: print(s,'NONE',r[:80].replace('\n',' '),flush=True); continue
        q=j['indicators']['quote'][0]; ad=j['indicators'].get('adjclose',[{}])[0].get('adjclose') or q['close']; z=zoneinfo.ZoneInfo(j['meta']['exchangeTimezoneName'])
        L=[]
        for i,c,a,o,v in zip(j['timestamp'],q['close'],ad,q['open'],q['volume']):
            d=(E+dt.timedelta(seconds=i)).astimezone(z).date()
            if c is not None and a is not None and d<dt.date(2025,7,1): L.append(f'{d},{o},{c},{a},{v}')
        open(f,'w').write('date,open,close,adj,vol\n'+'\n'.join(L)+'\n'); print(s,len(L),L[0][:10],L[-1][:10],flush=True); time.sleep(.25)
