"""CFTC reports, futures only and futures+options combined, 3 families, all markets kept, cut before July 2025 at the server."""
import subprocess,io,pandas as pd
O='/tmp/binfo/cot/'
B='report_date_as_yyyy_mm_dd,cftc_contract_market_code,contract_market_name,open_interest_all,'
F={'leg':('6dca-aqww','jun7-fc8e','noncomm_positions_long_all,noncomm_positions_short_all,comm_positions_long_all,comm_positions_short_all,nonrept_positions_long_all,nonrept_positions_short_all'),
'dis':('72hh-3qpy','kh3c-gbw2','m_money_positions_long_all,m_money_positions_short_all,prod_merc_positions_long,prod_merc_positions_short,swap_positions_long_all,swap__positions_short_all,other_rept_positions_long,other_rept_positions_short'),
'tff':('gpe5-46if','yw9f-hn96','lev_money_positions_long,lev_money_positions_short,asset_mgr_positions_long,asset_mgr_positions_short,dealer_positions_long_all,dealer_positions_short_all')}
def get(r,sel,y):
    b=subprocess.run(['curl','-s','-m','110','-G',f'https://publicreporting.cftc.gov/resource/{r}.csv','--data-urlencode','$select='+sel,'--data-urlencode',f"$where=report_date_as_yyyy_mm_dd>='{y}-01-01' and report_date_as_yyyy_mm_dd<'{min(y+5,2026)}-01-01' and report_date_as_yyyy_mm_dd<'2025-07-01'",'--data-urlencode','$limit=300000'],capture_output=True).stdout
    return pd.read_csv(io.BytesIO(b),dtype={'cftc_contract_market_code':str},low_memory=False)
for f,(a,c,s) in F.items():
    for k,r in(('fut',a),('com',c)):
        x=[get(r,B+s,y) for y in range(1985,2026,5)]; x=[z for z in x if len(z) and 'open_interest_all' in z]
        if not x: print(f,k,'EMPTY',get(r,B+s,2020).head()); continue
        x=pd.concat(x); x=x.rename(columns={'report_date_as_yyyy_mm_dd':'d','cftc_contract_market_code':'code','contract_market_name':'name','open_interest_all':'oi'}); x.d=pd.to_datetime(x.d); x=x[x.d<'2025-07-01']; x.to_parquet(O+f'{f}_{k}.parquet'); print(f,k,len(x),x.code.nunique(),x.d.min().date(),x.d.max().date(),flush=True)
