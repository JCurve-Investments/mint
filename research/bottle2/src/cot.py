import requests,pandas as pd,io
C={'GC':'088691','SI':'084691','HG':'085692','PL':'076651','PA':'075651','CL':'067651','HO':'022651','RB':'111659','NG':'023651','ZC':'002602','ZS':'005602','ZW':'001602','ZL':'007601','ZM':'026603','KC':'083731','SB':'080732','CC':'073732','CT':'033661','LE':'057642','HE':'054642'}
D=[]
for m,c in C.items():
    r=requests.get('https://publicreporting.cftc.gov/resource/72hh-3qpy.csv',params={'$limit':5000,'$where':f"cftc_contract_market_code='{c}' and report_date_as_yyyy_mm_dd<'2025-07-01T00:00:00'",'$select':'report_date_as_yyyy_mm_dd,open_interest_all,m_money_positions_long_all,m_money_positions_short_all,prod_merc_positions_long,prod_merc_positions_short'},timeout=60)
    x=pd.read_csv(io.StringIO(r.text)); x.columns=['d','oi','ml','ms','pl','ps']; x['m']=m; D.append(x); print(m,len(x),x.d.min() if len(x) else '',end=' | ')
pd.concat(D).to_parquet('/tmp/bk/cot.parquet')
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c'])
print([m+'=F' in set(y.m.unique()) for m in C],sorted(x for x in y.m.unique() if x.endswith('=F')))
