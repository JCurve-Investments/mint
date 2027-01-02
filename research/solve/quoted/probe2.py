"""file lists and dates only"""
import subprocess,re,sys
sys.path.insert(0,'/home/user/mint/research/solve/quoted'); from probe import *
L='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'
def ls(p):
    o=[];m=''
    while 1:
        x=subprocess.run(['curl','-s','--retry','3',f'{L}?prefix={p}&marker={m}'],capture_output=True,text=True).stdout; k=re.findall('<Key>([^<]+)',x); o+=k
        if '<IsTruncated>true' not in x: return sorted(re.search(r'(\d{4}-\d\d)\.zip',i).group(1) for i in o if i.endswith('.zip'))
        m=k[-1]
for s in('ADAUSD_210326','LTCUSD_230630','XRPUSD_250627','EOSUSD_210326','TRXUSD_210326','FILUSD_210326','ETCUSD_210326'):
    for k in('klines','markPriceKlines'): x=ls(f'data/futures/cm/monthly/{k}/{s}/1h/'); print(s,k,len(x),x[:1],x[-1:])
for s in 'ADA BCH BNB DOT LINK LTC SOL XRP ETH EOS TRX FIL ETC'.split(): x=ls(f'data/futures/cm/monthly/indexPriceKlines/{s}USD/1h/'); print(s,'index',len(x),x[:1],x[-1:])
Q='180928 181228 190329 190628 190927 191227 200327 200626 200925 201225 210326 210625 210924 211231 220325 220624 220930 221230 230331 230630 230929 231229 240329 240628 240927 241227 250328 250627'.split()
for c in 'ETH LTC XRP BCH'.split():
    for q in Q:
        y=int('20'+q[:2]); kra(f'FI_{c}USD_{q}',f'{y-1}-{q[2:4]}-01',f'20{q[:2]}-{q[2:4]}-{int(q[4:])+1 if int(q[4:])<30 else 30}')
