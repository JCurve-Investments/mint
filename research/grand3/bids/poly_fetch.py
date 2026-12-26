"""Polymarket, public on-chain record (Hugging Face: ieshuaganocry/polymarket-onchain-trades, CC BY 4.0). Day files 2022-11-21 to 2025-06-30 only; reduced and raw file removed."""
import pandas as pd,numpy as np,os,sys,subprocess,time,datetime as dt
O='/home/user/w/data/r3/bids/poly/';R='/home/user/w/run/r3/bids/raw/';os.makedirs(O,exist_ok=True);os.makedirs(R,exist_ok=True)
U='https://huggingface.co/datasets/ieshuaganocry/polymarket-onchain-trades/resolve/main/data/year%3D{y}/day_{d}.parquet'
lane,lanes=int(sys.argv[1]),int(sys.argv[2])
C=['event_type','asset_id','condition_id','block_number','block_timestamp','tx_hash','log_index','operation_type','size','price','wallet_address','counterparty','wallet_role','exchange','payout_rate','fee']
h=lambda s:pd.util.hash_array(s.astype(object).values).view('i8')
d0=dt.date(2022,11,21);days=[d0+dt.timedelta(i) for i in range((dt.date(2025,7,1)-d0).days)]
for i,d in enumerate(days):
    if i%lanes!=lane or os.path.exists(O+f't_{d}.parquet'): continue
    assert d<dt.date(2025,7,1)
    f=R+f'{d}.parquet'
    for k in range(6):
        if subprocess.run(['curl','-sfL','-m','300','-o',f,U.format(y=d.year,d=d)]).returncode==0: break
        time.sleep(5+10*k)
    else: print('missing',d,flush=True);continue
    x=pd.read_parquet(f,columns=C)
    s=x[x.event_type=='settlement'][['asset_id','condition_id','block_timestamp','payout_rate']]
    if len(s): s.to_parquet(O+f's_{d}.parquet')
    t=x[(x.event_type=='trade')&(x.wallet_role=='taker')]
    o=pd.DataFrame(dict(asset=t.asset_id.astype('category'),ts=t.block_timestamp.astype('datetime64[s]'),blk=t.block_number.astype('i4'),log=t.log_index.astype('i4'),tx=h(t.tx_hash),buy=(t.operation_type=='buy'),n=t['size'].astype('f4'),p=t.price.astype('f4'),fee=t.fee.astype('f4'),tk=h(t.wallet_address),mk=h(t.counterparty),neg=(t.exchange=='NegRiskExchange'))).sort_values(['blk','log'])
    o.to_parquet(O+f't_{d}.parquet.tmp',compression='zstd');os.replace(O+f't_{d}.parquet.tmp',O+f't_{d}.parquet');os.remove(f)
    if d.day==1: print(time.strftime('%X'),d,len(o),flush=True)
print('done')
