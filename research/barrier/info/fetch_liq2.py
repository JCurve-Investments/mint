"""Bitfinex forced trades on the days Bitcoin breaks its 20-day range."""
import subprocess,json,time; from lib import *
p=pd.read_csv('/tmp/binfo/obm/price.csv',parse_dates=['time']).set_index('time').PriceUSD['2019-06':]; r=np.log(p).diff().to_frame('B'); s=breaks(p.to_frame('B'),r).B; D=s.index[s!=0]; print(len(D),D[0],D[-1],flush=True); O=[]; cnt=[]
for d in D[::-1]:
    lo=d.value//10**6; end=lo+86400000-1; n=0
    while True:
        for k in range(12):
            try: j=json.loads(subprocess.run(['curl','-s','-m','60',f'https://api-pub.bitfinex.com/v2/liquidations/hist?limit=500&start={lo}&end={end}'],capture_output=True).stdout)
            except Exception: j=['error']
            if not(j and j[0]=='error'): break
            time.sleep(12)
        if not j or j[0]=='error': break
        q=[(x[0][1],x[0][2],x[0][4],x[0][5],x[0][6],x[0][8],x[0][9],x[0][11]) for x in j if x[0][2]>=lo]; O+=q; n+=len(q); e=min(x[0][2] for x in j); 
        if len(j)<500 or e<=lo: break
        end=e-1; time.sleep(1.5)
    cnt.append((d,n,bool(j and j[0]=='error'))); print(d.date(),n,flush=True); time.sleep(1.5)
    if len(cnt)%20==0: pd.DataFrame(O,columns=['id','t','s','amt','base','match','sold','px']).drop_duplicates().to_parquet('/tmp/binfo/liq.parquet')
pd.DataFrame(O,columns=['id','t','s','amt','base','match','sold','px']).drop_duplicates().to_parquet('/tmp/binfo/liq.parquet'); print('done',cnt[-5:])
