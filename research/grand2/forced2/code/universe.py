"""Point-in-time universes from daily bars: (a) contracts ranked 101-250, (b) spot pairs ranked 1-100, by dollar volume of the previous month."""
import sys;from common import *
from concurrent.futures import ThreadPoolExecutor
LS='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix='
def ls(p):
    o=[];mk=''
    while 1:
        x=fetch(LS+p+('&marker='+mk if mk else '')).decode();o+=re.findall(r'<Key>([^<]+\.zip)</Key>',x)
        if '<IsTruncated>true' not in x: return o
        m=re.findall(r'<NextMarker>([^<]+)',x);mk=m[0] if m else re.findall(r'<Key>([^<]+)</Key>',x)[-1]
NOTCOIN={'BTCDOMUSDT','DEFIUSDT','FOOTBALLUSDT','BLUEBIRDUSDT','PAXGUSDT','XAUTUSDT','XAUUSDT','XAGUSDT'}   # same exclusions as the old contract universe
STABLE=set('USDC BUSD TUSD PAX USDP USDS USDSB FDUSD DAI SUSD AEUR EURI XUSD USD1 BFUSD EUR GBP AUD BRL TRY RUB UAH NGN ZAR IDRT BIDR BKRW BVND VAI'.split())
def ok(s): b=s[:-4];return b not in STABLE and not(re.search(r'(UP|DOWN|BULL|BEAR)$',b) and b not in('JUP','SYRUP','SUPER'))
if __name__=='__main__':
    S=[s for s in open(RUN+'spot.txt').read().split() if s.isascii() and ok(s)];f=DD+'spot1d.parquet';print(len(S),'spot pairs; dropped',[s for s in open(RUN+'spot.txt').read().split() if s.isascii() and not ok(s)])
    ONLYA=len(sys.argv)>1
    if not os.path.exists(f) and not ONLYA:
        with ThreadPoolExecutor(24) as ex: K=[k for q in ex.map(lambda s:ls(f'data/spot/monthly/klines/{s}/1d/'),S) for k in q if '2017-11'<=k[-11:-4]<='2025-06']
        print(len(K),'daily files',flush=True)
        def g(k):
            x=pd.read_csv(io.BytesIO(rows(fetch(BASE+k[5:]))),header=None,usecols=[0,1,4,7]);return k.split('/')[4],k[-11:-4],len(x),x[7].sum()
        with ThreadPoolExecutor(24) as ex: R=list(ex.map(g,K))
        pd.DataFrame(R,columns=['sym','m','days','qv']).to_parquet(f)
    d=pd.read_parquet(f) if not ONLYA else pd.DataFrame(dict(m=[],days=[],qv=[],sym=[]));ms=[str(p) for p in pd.period_range('2018-01','2025-06',freq='M')];pv=lambda m:str(pd.Period(m)-1);V={};A={}
    for m in ms:
        x=d[(d.m==pv(m))&(d.days>=20)].sort_values('qv',ascending=False);V[m]=[[a,b,i+1] for i,(a,b) in enumerate(zip(x.sym[:100],x.qv[:100]))]
    c=pd.read_csv('/home/user/w/data/r2/intraday/d1/all.csv',header=None,usecols=[0,1,8]);c.columns=['sym','ts','qv'];c['qv']=pd.to_numeric(c.qv,errors='coerce');c['m']=pd.to_datetime(c.ts,unit='ms').dt.strftime('%Y-%m')
    U=json.load(open('/home/user/w/data/r2/intraday/universe.json'));c=c[(c.qv>0)&~c.sym.str.contains('SETTLED')];g=c.groupby(['m','sym']).agg(qv=('qv','sum'),n=('ts','nunique'));g=g[g.n>=20].qv
    for m in ms:
        if m<'2021-01': continue
        x=g[pv(m)].sort_values(ascending=False);x=x[[s.endswith('USDT') and s.isascii() for s in x.index]];top={u[0] for u in U[m]};q=[(s,v) for s,v in x.items() if s not in top and ok(s) and s not in NOTCOIN][:150];A[m]=[[s,v,101+i] for i,(s,v) in enumerate(q)]
        if m in('2021-01','2023-01','2025-06'): print(m,'check old top 100 = my top 100:',len(top&set(x.index[:100])),'contracts',len(x),'set a',len(A[m]))
    json.dump(dict(a=A,b=V),open(DD+'universe.json','w'))
    print({m:len(V[m]) for m in ms if m[-2:] in('01','07')},{m:len(A[m]) for m in A if m[-2:] in('01','07')},'files a',sum(map(len,A.values())),'b',sum(map(len,V.values())))
