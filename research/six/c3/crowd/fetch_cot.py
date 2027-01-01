import subprocess,io,pandas as pd
M={'metal':{'GC':['088691'],'SI':['084691'],'HG':['085692'],'PL':['076651'],'PA':['075651']},
'energy':{'CL':['067651'],'HO':['022651'],'RB':['111652','111659'],'NG':['023651']},
'farm':{'ZC':['002601','002602'],'ZS':['005601','005602'],'ZW':['001601','001602'],'KE':['001611','001612'],'ZL':['007601'],'ZM':['026603'],'KC':['083731'],'SB':['080732'],'CC':['073732'],'CT':['033661'],'OJ':['040701'],'LE':['057642'],'HE':['054641','054642'],'GF':['061641']},
'fx':{'6E':['094741','099741'],'6J':['097741'],'6B':['096742'],'6C':['090741'],'6A':['232741'],'6S':['092741'],'6M':['095741'],'6N':['112741'],'DX':['098662']},
'rate':{'ZB':['020601'],'ZN':['043602'],'ZF':['044601'],'ZT':['042601'],'ED':['132741','134741']},
'share':{'ES':['138741','13874A'],'NQ':['209742'],'YM':['124603'],'RTY':['239741','23977A','239742'],'NK':['240741']},'btc':{'BTC':['133741']}}
def get(r,sel,w):
    b=subprocess.run(['curl','-s','-m','100','-G',f'https://publicreporting.cftc.gov/resource/{r}.csv','--data-urlencode','$select='+sel,'--data-urlencode','$where='+w+" and report_date_as_yyyy_mm_dd<'2025-07-01'",'--data-urlencode','$limit=200000'],capture_output=True).stdout
    return pd.read_csv(io.BytesIO(b),dtype={'cftc_contract_market_code':str})
k={c:(g,m) for g,q in M.items() for m,l in q.items() for c in l}; ins='cftc_contract_market_code in('+','.join(f"'{c}'" for c in k)+')'; B='report_date_as_yyyy_mm_dd,cftc_contract_market_code,open_interest_all,'
for f,r,s in[('legacy','6dca-aqww','noncomm_positions_long_all,noncomm_positions_short_all,noncomm_postions_spread_all'),('disagg','72hh-3qpy','m_money_positions_long_all,m_money_positions_short_all,m_money_positions_spread'),('tff','gpe5-46if','lev_money_positions_long,lev_money_positions_short,lev_money_positions_spread')]:
    x=get(r,B+s,ins); 
    if len(x.columns)<6: print(f,x.columns.tolist()[:3],x.head()); continue
    x.columns=['d','code','oi','l','s','sp']; x.d=pd.to_datetime(x.d); x['g']=x.code.map(lambda c:k[c][0]); x['m']=x.code.map(lambda c:k[c][1]); x=x[x.d<'2025-07-01'].drop_duplicates(['d','code']).sort_values(['code','d']); x.to_parquet(f'raw/{f}.parquet'); print(f,len(x),x.code.nunique(),x.d.min(),x.d.max())
