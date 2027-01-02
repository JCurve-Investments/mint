"""Usage: fetch.py COIN ...  Downloads to /tmp/quoted. Prints counts and dates only. Monthly files up to 2025-06 only; API answers cut at 30 June 2025."""
import subprocess,re,io,zipfile,sys,os,time,csv
import concurrent.futures as cf
sys.path.insert(0,'/home/user/mint/research/solve/quoted'); from probe import get,ts,d
L='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'; B='https://data.binance.vision/'; R='/tmp/quoted/'; END=ts('2025-07-01')
def ls(p,ext='.zip',delim=''):
    o=[];m=''
    while 1:
        x=subprocess.run(['curl','-s','--retry','3',f'{L}?prefix={p}&marker={m}{delim}'],capture_output=True,text=True).stdout; k=re.findall('<Key>([^<]+)',x); o+=k
        if delim: return re.findall('<Prefix>([^<]+)</Prefix>',x)
        if '<IsTruncated>true' not in x: return [i for i in o if i.endswith('.zip') and re.search(r'(\d{4}-\d\d)\.zip',i).group(1)<'2025-07']
        m=k[-1]
def one(k):
    f=R+'bn/z_'+k.replace('/','_')
    for _ in range(3):
        if not os.path.exists(f): subprocess.run(['curl','-s','-f','--retry','3',B+k,'-o',f])
        try: z=zipfile.ZipFile(f); t=z.read(z.namelist()[0]).decode(); break
        except Exception: t=None; os.path.exists(f) and os.remove(f)
    if t is None: print('bad',k); return []
    o=[]
    for r in csv.reader(io.StringIO(t)):
        if r and r[0].isdigit():
            a=int(r[0]); a=a//1000 if a<1e14 else a//10**6
            if a<END: o.append((a,r[4],r[7]))      # open time of the hour, close, coin volume
    return o
def binance(c):
    S=[x.split('/')[-2] for x in ls(f'data/futures/cm/monthly/klines/{c}USD_2',delim='&delimiter=/')]; S=[s for s in S if s[-6:]<'251227']
    J=[(f'{s}.trade',f'data/futures/cm/monthly/klines/{s}/1h/') for s in S]+[(f'{s}.mark',f'data/futures/cm/monthly/markPriceKlines/{s}/1h/') for s in S]+[(f'{c}.index',f'data/futures/cm/monthly/indexPriceKlines/{c}USD/1h/')]
    with cf.ThreadPoolExecutor(8) as e:
        for n,p in J:
            rows=sorted({r[0]:r for q in e.map(one,ls(p)) for r in q}.values())
            with open(R+'bn/'+n+'.csv','w') as f: f.write('t,c,v\n'+'\n'.join(','.join(map(str,r)) for r in rows))
    print(c,len(S),S[0],S[-1],flush=True)
Q='200327 200626 200925 201225 210326 210625 210924 211231 220325 220624 220930 221230 230331 230630 230929 231229 240329 240628 240927 241227 250328 250627 250926'.split()
def kraken(c):
    n=0
    for q in Q:
        y,m,dd=2000+int(q[:2]),int(q[2:4]),int(q[4:]); z=min(ts(f'{y}-{m:02d}-{dd:02d}')+86400,END); a=z-400*86400; rows={}
        for k in range(a,z,60*86400):
            _,j=get(f'https://futures.kraken.com/api/charts/v1/trade/FI_{c}USD_{q}/1h?from={k}&to={min(k+60*86400,z)-1}')
            for x in (j.get('candles',[]) if isinstance(j,dict) else []):
                t=x['time']//1000
                if t<END: rows[t]=(t,x['close'],x['volume'])
        if rows: open(R+f'kr/{c}USD_{q}.csv','w').write('t,c,v\n'+'\n'.join(','.join(map(str,rows[t])) for t in sorted(rows))); n+=1
    print('kraken',c,n,flush=True)
def coinbase(c,a='2019-03-01',b='2020-10-05'):
    rows={}; t=ts(a); z=ts(b); iso=lambda x:d(x).replace(' ','T')+':00:00Z'
    while t<z:
        _,j=get(f'https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=3600&start={iso(t)}&end={iso(min(t+299*3600,z))}')
        if isinstance(j,list):
            for x in j: rows[x[0]]=(x[0],x[4],x[5])
        t+=300*3600; time.sleep(.15)
    open(R+f'cb/{c}.csv','w').write('t,c,v\n'+'\n'.join(','.join(map(str,rows[t])) for t in sorted(rows))); print('coinbase',c,len(rows),flush=True)
M=dict(zip(range(1,13),'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()))
def deribit(c):
    n=0
    for q in ['190628','190927','191227']+Q:
        y,m,dd=2000+int(q[:2]),int(q[2:4]),int(q[4:]); z=min(ts(f'{y}-{m:02d}-{dd:02d}')+86400,END); a=z-280*86400; rows={}
        for k in range(a,z,90*86400):
            _,j=get(f'https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={c}-{dd}{M[m]}{q[:2]}&start_timestamp={k*1000}&end_timestamp={(min(k+90*86400,z)-1)*1000}&resolution=60')
            r=j.get('result',{}) if isinstance(j,dict) else {}
            for t,x,v in zip(r.get('ticks',[]),r.get('close',[]),r.get('volume',[])):
                if t//1000<END: rows[t//1000]=(t//1000,x,v)
            time.sleep(.1)
        if rows: open(R+f'drb/{c}USD_{q}.csv','w').write('t,c,v\n'+'\n'.join(','.join(map(str,rows[t])) for t in sorted(rows))); n+=1
    print('deribit',c,n,flush=True)
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,c=a.split(':'); dict(bn=binance,kr=kraken,cb=coinbase,drb=deribit)[k](c)
