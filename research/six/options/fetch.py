"""All requests end on or before 30 June 2025. usage: fetch.py idx | opt YYYY"""
import json,os,sys,time,urllib.request,urllib.error,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
R='/tmp/opt6/'; H={'User-Agent':'Mozilla/5.0'}; CUT=1751328000000
def get(u,n=6):
    if 'stlouisfed' in u: import subprocess; d=subprocess.run(['curl','-s','-m','40',u],capture_output=True).stdout; return d if d[:4]==b'obse' else None
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code in(400,404): return None
        except Exception: pass
        time.sleep(1.5*(k+1))
    return None
if sys.argv[1]=='idx':
    for s in 'GVZCLS OVXCLS VXSLVCLS EVZCLS VXEEMCLS VXEWZCLS VXFXICLS VXGDXCLS VXXLECLS VXNCLS RVXCLS VXDCLS VIXCLS DTB3'.split():
        d=get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&coed=2025-06-30'); 
        if d: open(R+s+'.csv','wb').write(d); print(s,d.decode().strip().split('\n')[1],d.decode().strip().split('\n')[-1])
        else: print('FAILED',s)
    for m in 'GLD USO SLV FXE EEM EWZ FXI GDX XLE QQQ IWM DIA SPY GLDI SLVO USOI ^PUT'.split():
        d=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{m.replace("^","%5E")}?period1=0&period2=1751313600&interval=1d&events=div%2Csplit'); 
        if not d: print('FAILED',m); continue
        r=json.loads(d)['chart']['result'][0]; q=r['indicators']['quote'][0]; ix=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
        a=pd.DataFrame(dict(c=q['close'],adj=r['indicators']['adjclose'][0]['adjclose']),ix); a=a[~a.index.duplicated()].dropna(); assert a.index.max()<pd.Timestamp('2025-07-01'); a.to_csv(R+'y_'+m.strip('^')+'.csv'); print(m,len(a),a.index[0].date(),a.index[-1].date()); time.sleep(.5)
    j=1751327999000; L=[]
    while j: r=json.loads(get(f'https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp=1609459200000&end_timestamp={j}&resolution=1D'))['result']; L+=r['data']; j=r.get('continuation')
    d=pd.DataFrame(L,columns=['t','o','h','l','c']).drop_duplicates('t').sort_values('t'); assert d.t.max()<CUT; d.to_csv(R+'dvol.csv',index=False); print('dvol',len(d))
    f=R+'inst.parquet'; r=json.loads(get('https://history.deribit.com/api/v2/public/get_instruments?currency=BTC&kind=option&expired=true&include_old=true&count=10000'))['result']
    pd.DataFrame([(x['instrument_name'],x['expiration_timestamp'],x['creation_timestamp'],x['strike'],x['option_type'][0].upper()) for x in r if x['expiration_timestamp']<CUT],columns=['name','exp','created','K','cp']).drop_duplicates('name').to_parquet(f)
if sys.argv[1]=='opt':
    y=int(sys.argv[2]); I=pd.read_parquet(R+'inst.parquet'); P=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).close; G={e:g for e,g in I.groupby('exp')}; E=np.array(sorted(G)); J=[]
    for d in pd.date_range(f'{y}-01-01',min(pd.Timestamp(f'{y}-12-31'),pd.Timestamp('2025-06-26')),freq='3D'):
        t=int(d.timestamp()*1000); S=P.get(d,np.nan)       # price at the day's opening (00:00 UTC); trades of the 24 hours around it
        for T,lo,hi in((30,18,50),(90,60,150)):
            c=[e for e in E if lo*864e5<e-t<hi*864e5 and (G[e].created<t-864e5).sum()>=8]
            if not c or S!=S: continue
            e=min(c,key=lambda e:abs(e-t-T*864e5)); g=G[e]; g=g[g.created<t-432e5]; 
            nr=lambda cp,k,m: g[g.cp==cp].assign(z=(g.K/S-k).abs()).nsmallest(m,'z').name.tolist()
            for n in set(nr('C',1,2)+nr('P',1,2)+nr('C',1.1,2)+nr('P',.9,1)): J.append((str(d.date()),T,int(e),n,t))
    def one(j):
        a,b=j[4]-43200000,min(j[4]+43200000,CUT-1); r=get(f'https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={j[3]}&start_timestamp={a}&end_timestamp={b}&resolution=60')
        if not r: return []
        r=json.loads(r)['result']; return [(*j[:4],x,c,v) for x,c,v in zip(r.get('ticks',[]),r.get('close',[]),r.get('volume',[])) if v>0]
    with ThreadPoolExecutor(12) as ex: L=[x for q in ex.map(one,J) for x in q]
    pd.DataFrame(L,columns=['d','T','exp','name','t','c','v']).to_parquet(R+f'opt_{y}.parquet'); print(y,len(J),'requests',len(L),'traded hours')
