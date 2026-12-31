"""holdings loader, cut at 30 June 2025 at load; raw data stays in /tmp"""
import pandas as pd,numpy as np
END=pd.Timestamp('2025-07-01')
def hold():
    d=pd.read_excel('/tmp/bk/gld_holdings.xlsx',sheet_name='US GLD Historical Archive'); d.columns=['date','close','ozps','nav1030','ind415','mid415','prem','vol','oz','tonnes','tna']
    d['date']=pd.to_datetime(d.date,format='%d-%b-%Y',errors='coerce'); d=d[d.date.notna()&(d.date<END)].set_index('date').sort_index()
    return d.apply(lambda s: pd.to_numeric(s.astype(str).str.replace('[$,%]','',regex=True),errors='coerce'))
def px(s): 
    d=pd.read_csv(f'/tmp/e8/raw/b1/{s}.csv',index_col=0,parse_dates=True); return d[d.index<END]
