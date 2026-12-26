"""Samples behind the audit table: re-reads public copies and file dates. usage: audit.py"""
from com import *
import urllib.request,io,zipfile,tarfile,re,time
from email.utils import parsedate_to_datetime as pdt
rs=np.random.default_rng(7);O={}
def head(u):
    try: r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=40);return pdt(r.headers['Last-Modified'])
    except Exception as e: return None
def lagtest(nm,pat,syms,a,b,n=40):
    L=[]
    for _ in range(n):
        s=rs.choice(syms);d=pd.Timestamp(a)+pd.Timedelta(days=int(rs.integers((pd.Timestamp(b)-pd.Timestamp(a)).days)));h=head(f'https://data.binance.vision/data/futures/{pat.format(s=s,d=d.date())}')
        if h: L.append((pd.Timestamp(h).tz_localize(None)-d-pd.Timedelta(days=1)).total_seconds()/3600)
    L=np.array(L);O[nm]=dict(n=len(L),hours_after_day_end_median=float(np.median(L)),share_within_2_days=float((L<48).mean()),share_over_30_days=float((L>720).mean()));print(nm,O[nm],flush=True)
lagtest('Binance depth file','um/daily/bookDepth/{s}/{s}-bookDepth-{d}.zip',UNI['depth'][:15],'2023-01-02','2025-06-29')
lagtest('Binance coin-margined liquidations','cm/daily/liquidationSnapshot/{s}/{s}-liquidationSnapshot-{d}.zip',['SOLUSD_PERP','ETHUSD_PERP','BTCUSD_PERP','ADAUSD_PERP'],'2023-06-26','2024-10-12')
# duplicate rows in the liquidation files
z=[]
for d in('2023-09-11','2024-03-05','2024-08-05'):
    b=urllib.request.urlopen(f'https://data.binance.vision/data/futures/cm/daily/liquidationSnapshot/ETHUSD_PERP/ETHUSD_PERP-liquidationSnapshot-{d}.zip',timeout=60).read();q=zipfile.ZipFile(io.BytesIO(b));x=pd.read_csv(q.open(q.namelist()[0]));z.append(float(x.duplicated().mean()))
O['share of repeated rows in liquidation files']=z;print(z)
# Kraken: read twice, one day apart or more (older local copy of Bitcoin) and gaps
k=pd.read_csv('/tmp/e8/raw/kraken.csv');O['kraken older copy columns']=list(k.columns);print(k.head(2).to_string(),len(k))
# SPF and GDPNow stamps
sp=pd.read_parquet(D+'lib/spf.parquet');v=pd.to_datetime(sp.vintage.drop_duplicates()).sort_values();O['SPF']=dict(surveys=len(v),day_of_quarter=[int(np.percentile([(t-t.to_period('Q').start_time).days for t in v],p)) for p in(5,50,95)],usable_late=str(max((t-t.to_period('Q').start_time).days for t in v)));print(O['SPF'])
g=pd.read_parquet(D+'lib/gdpnow_archive.parquet');a=pd.read_parquet(D+'lib/alfred_GDPNOW.parquet');m=g.assign(v=g.vintage).merge(a.assign(v=a.vintage),on=['event_time','v']);O['GDPNow archive against ALFRED same day']=dict(n=len(m),equal=float((abs(m.value_x-m.value_y)<.006).mean()));print(O['GDPNow archive against ALFRED same day'])
# option trades before the lock only
t=tarfile.open('/mnt/project-files/hyb2_raw/deribit_btc_option_trades_2024-11-21_2025-06-30.tar');n=t.getnames();O['Deribit trades tar']=dict(files=len(n),first=n[:2],last=n[-2:]);print(O['Deribit trades tar'])
# Kalshi: spreads before releases
q=pd.read_parquet(D+'lib/kalshi.parquet');O['Kalshi']=dict(events=int(q.event.nunique()),first=str(q.release_time_utc.min())[:10],median_spread_cents=float(100*(q.ask-q.bid).median()),by_contract=q.groupby('contract').event.nunique().to_dict(),by_year=q.groupby(q.release_time_utc.dt.year).event.nunique().to_dict());print(O['Kalshi'])
save('audit.json',O)
