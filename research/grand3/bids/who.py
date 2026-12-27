"""Polymarket: who sends the orders that run away (wallets are public there). And: random-hour control for both venues."""
import numpy as np,pandas as pd,json
import eng,mech
RUN=eng.MY;out={}
for v,fs in(('kalshi',['panel_kalshi.parquet']),('poly',['panel_poly_A.parquet','panel_poly_B.parquet'])):
    d=pd.concat([pd.read_parquet(RUN+f,columns=['g','h','last','fair','bid','v','event','fill']).assign(event=lambda x:x.event.astype(str)) for f in fs]);d=d[(d.bid>=1)&d.v.notna()&(d.h>=(1719792000 if v=='kalshi' else 0))];s=d.sample(frac=1,random_state=1).drop_duplicates('g');x=100*(1-s.v)-(100-s['last']);a=eng.cl(x,s.event);out[v+' NO at the last price, one random hour a contract']=[len(s),round(a[0],2),round(a[1],2)]
z=np.load(RUN+'poly_use.npz');tk=z['tk'];F=[]
yn=pd.read_parquet('/home/user/w/data/r3/bids/poly/markets2.parquet',columns=['yn']).yn.values;kk=(z['p']>0)&(z['p']<100)&(z['n']>0)&yn[z['g']];T=[z[c][kk] for c in('g','ts','p','n','y')];tkk=tk[kk]
q=pd.concat([pd.read_parquet(RUN+f'poly_yn_{h}.parquet') for h in 'AB'],ignore_index=True);q=mech.feat(q,T);i=q.ix.astype(int).values;q['tk']=tkk[i]
u,c=np.unique(tk,return_counts=True);n=pd.Series(c,index=u);q['wal_trades']=n.reindex(q.tk).values
vc=q.tk.value_counts();out|=dict(fills=len(q),wallets=int(len(vc)),fills_from_wallets_seen_once=round(float((vc==1).sum()/len(q)),2),top5_wallet_share=round(float(vc.head(5).sum()/len(q)),2),top20=round(float(vc.head(20).sum()/len(q)),2))
q['loss']=(q.px-q.r60).clip(0)*q.ord/100;out['median trades of these wallets in these markets']=float(q.wal_trades.median());B=pd.cut(q.wal_trades,[0,10,100,1000,1e9],labels=['to 10','11-100','101-1000','over 1000']);R=[]
for l,r in q.groupby(B,observed=True): a=eng.two(r);b=eng.two(r,r.s);R.append(dict(wallet_trades=l,n=len(r),wallets=r.tk.nunique(),count=round(a[0],1),se=round(a[1],1),size=round(b[0],1),size_se=round(b[1],1),usd=round((r.s*r.pnl).sum()/100)))
print(pd.DataFrame(R).to_string(index=False));out['by_wallet_activity']=R
# does the same wallet go on buying?  exact repeated sizes?
nx=[];sec=[]
for a in i:
    j=a+1;t0=T[1][a];same=False;oth=False
    while j<len(T[0]) and T[0][j]==T[0][a] and T[1][j]<t0+60:
        if T[4][j] and T[1][j]>t0+1:
            if tkk[j]==tkk[a]: same=True
            else: oth=True
        j+=1
    nx.append(same);sec.append(oth)
q['same']=nx;q['oth']=sec;R=[]
for l,k in(('nobody buys again within a minute',~q.same&~q.oth),('same wallet buys again',q.same&~q.oth),('another wallet follows',q.oth)): r=q[k];a=eng.two(r);b=eng.two(r,r.s);R.append(dict(what=l,n=len(r),count=round(a[0],1),se=round(a[1],1),size=round(b[0],1),size_se=round(b[1],1)))
print(pd.DataFrame(R).to_string(index=False));out['who_follows']=R
sz=q.ord.round(2);out['round order sizes (multiple of 5)']=round(float((np.abs(sz/5-np.round(sz/5))<1e-6).mean()),2);out['median loss of the sender within the hour, dollars']=round(float(q.loss.median()),1);out['90th percentile']=round(float(q.loss.quantile(.9)),1);out['most common sizes']={str(k):int(v) for k,v in sz.round().value_counts().head(8).items()}
out['back 20 cents: 1 min, 5 min, 1 h, 1 day']=[round(float((q.back20<x).mean()),2) for x in(60,300,3600,86400)]
k=pd.read_parquet(RUN+'mech_kalshi.parquet');k=k[k.t>='2024-07-01'];sz=k.ord;out['kalshi common sizes']={str(a):int(v) for a,v in sz.round().value_counts().head(8).items()};out['kalshi back 20']=[round(float((k.back20<x).mean()),2) for x in(60,300,3600,86400)];out['kalshi one print orders']=round(float((k.prints==1).mean()),2)
k['mod']=k.t.dt.minute;out['kalshi first 5 min of the hour share of fills']=round(float((k['mod']<5).mean()),2)
print(json.dumps(out,indent=1,default=str));json.dump(out,open('out/who.json','w'),indent=1,default=str)
