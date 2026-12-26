"""Sampled account figures rebuilt with bench/blind_engine-independent sums: MINT recorded, contracts + T-bills at real funding, gold fund and zone only, growth on two gold prices, MINT 30 days after a 4% loss."""
import sys,os; os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/refine/final/code')
from lib import *
g=lambda r:(round(100*(np.prod(1+r)**(365/len(r))-1),2),round(100*float((1-np.cumprod(1+r)/np.maximum(np.maximum.accumulate(np.cumprod(1+r)),1)).max()),2))
w=slice('2020-01-01','2025-06-26'); r0=K.ledger(M3,m1['wb'],m1['wg'],'recorded').total; print('recorded 3%',g(r0[w].values),'gold fund and zone',g(K.ledger(M3,m1['wb'],m1['wg'],'sure').total[w].values))
ma=mint(MA); ra=K.ledger(MA,ma['wb'],ma['wg'],'recorded').total; rc=K.ledger(MA,ma['wb'],ma['wg'],dict(design='C')).total; print('contracts against record at real funding',round(36500*float((rc-ra)[w].mean()),2)); rc=K.ledger(M3,m1['wb'],m1['wg'],dict(design='C')).total; print('same at 3%',round(36500*float((rc-r0)[w].mean()),2))
print('MINT future / fund closes',g(P['MINT original'][w].values),g(S['Original Best MINT'][w].values))
b=account(M3,m1); e=(1+b).cumprod(); pk=e.cummax().clip(lower=1); q=(e/pk-1).values; s=b.index; i=0; o=[]
while i<len(q):
    if q[i]<=-.04:
        o.append(100*(np.prod(1+b.values[i+1:i+31])-1)); 
        while i<len(q) and q[i]<0: i+=1
    i+=1
print('30 days after first 4% loss',len(o),round(np.mean(o),2),sum(np.array(o)>0),sum(np.array(o)<0))
