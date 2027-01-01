from m1x import *
def coinref():
    o={}
    b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv'); b.columns=[c.lower() for c in b.columns]; tc=b.columns[0]; t=pd.to_datetime(b[tc],unit='s') if b[tc].dtype!=object else pd.to_datetime(b[tc]); b=pd.DataFrame(dict(t=(t-pd.Timestamp(0))//pd.Timedelta(seconds=1),o=b['open'])); b=b[b.t<1751328000]
    s=pd.read_parquet('/tmp/payers/spot.parquet'); F={'GBTC':b}|{n:s[s.s==c] for n,c in(('ETHE','ETH'),('ETCG','ETC'),('LTCN','LTC'),('BCHG','BCH'))}
    for n,f in F.items(): o[n]=coin16(f,n)
    return o
if __name__=='__main__':
    C=coinref(); END={'GBTC':'2024-01-10','ETHE':'2024-07-22'}; N={}
    for n,c in C.items():
        c=c.reindex(A.index)
        for lag in(1,0):
            x=switch(n,c,W,K,.004,lag,end=END.get(n)); r=line(f'M1d {n} lag{lag}',x,.004)
            if lag: N[n]=r; N[n+'2']=r-x.turn*.004
    P=pd.DataFrame(N); a=[n for n in C]; m=P[a].mean(axis=1); print('pool equal',st(m),'double',st(P[[n+'2' for n in a]].mean(axis=1)),(100*m.groupby(m.index.year).sum()).round(1).to_dict()); m=P[a[1:]].mean(axis=1).dropna(); print('without GBTC',st(m),(100*m.groupby(m.index.year).sum()).round(1).to_dict())
    print('gap GBTC by year end',{y:round(float(100*v),1) for y,v in gap('GBTC',C['GBTC'].reindex(A.index)).groupby(lambda i:i.year).last().items()})
