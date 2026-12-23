import sys,os,json,numpy as np,pandas as pd
sys.path.insert(0,"/home/user/mint/research/ideal/filter"); sys.path.insert(0,"/home/user/mint/research/ideal/news"); os.environ["TRY"]="3"
import filter1 as f, news1 as nw
from scipy import stats as st
sys.argv=["x"]
# 1 card text really comes from the 24h window ending 2h before the buy, and maps to that buy
K=json.load(open(nw.HERE+"/data/key.json")); h=nw.heads("btc"); ts=np.array([x[0] for x in h]); G=nw.groups("btc"); C=open(nw.HERE+"/data/cards_btc.txt").read().split("\n"); bad=0
for i in range(0,670,7):
    b=G[K["btc"][i]][0]["t0"]; w={nw.mask(x[1]) for x in h if b-26*3600<=x[0]<b-2*3600}
    for s in C[i].split("| ",1)[1].split(" / "):
        q=s.split("] ",1)[-1] if s.startswith("[") else s; bad+=not any(q in m or m in q for m in w)
print("titles outside window:",bad)
# 2 same results from an independent count: fade of MINT 30-day rule, one coin
A=pd.read_parquet("/tmp/w/rd/coins.parquet"); c=A[A.s=="ETHUSDT"].sort_values("date").set_index("date").c; on=c>c.shift(30); e=on&~on.shift(1,fill_value=False); x=~on&on.shift(1,fill_value=False); X=c.index[x]; r=[]
for d in c.index[e]:
    q=X[X>d]
    if len(q) and d>=pd.Timestamp("2018-06-01"): r.append(np.log(c[q[0]]/c[d])-.003)
print("ETH buys",len(r),"fade %",round(100*np.mean(np.array(r)<=0),1))
# 3 power: plant a gap in the real fade outcomes, keep month clusters
sys.argv=["m","/tmp/w/rd","/tmp/w/px/bn"]; sys.path.insert(0,"/home/user/mint/research/ideal/markets"); import markets1 as m
rng=np.random.default_rng(5)
for nm,T in (("coins",m.coins()[0]),("others",m.others()[0])):
    fd=np.array([t["r"]<=0 for t in T],float); mo=np.array([t["d"].strftime("%Y%m") for t in T])
    for gap in (.10,.15,.20):
        k=0
        for _ in range(200):
            p=np.where(fd==1,.5+gap/2/ (4*fd.mean()*(1-fd.mean()))*2*(1-fd.mean()),.5-gap/2/(4*fd.mean()*(1-fd.mean()))*2*fd.mean()); no=rng.random(len(fd))<p; d,s,z=f.diff(fd,no,mo); k+=d>=.10 and st.norm.sf(z)<.05/4
        print(nm,gap,"found %",k/2)
