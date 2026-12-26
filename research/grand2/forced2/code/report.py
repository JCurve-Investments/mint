"""Registered tests and everything that must be shown beside them. usage: report.py [quiet]"""
from eng2 import *
from scipy import stats
UU=json.load(open(DD+'universe.json'));S0,E0=pd.Timestamp('2018-01-01'),pd.Timestamp('2025-06-30');IX=pd.date_range(S0,E0)
def day(ts): return pd.to_datetime(ts,unit='ms').dt.floor('D')
def get(k):
    X=[pd.read_parquet(RUN+f'fills/{k}_{m}.parquet') for m in sorted(UU[k]) if os.path.exists(RUN+f'fills/{k}_{m}.parquet')]
    r=pd.concat([x for x in X if len(x)],ignore_index=True);r['w']=.10/np.maximum(100,r.nset);r['m']=pd.to_datetime(r.ts,unit='ms').dt.strftime('%Y-%m');r['d']=day(r.ts);return r
def net(r,k,mu=1,h=None,col='raw'):
    h=(k=='a') if h is None else h
    c=(np.where(r.g>0,.002,.0002)+.002) if k=='a' else (np.where(r.g>0,.0025,.001)+.0025)
    return r[col]-(r.btc if h else 0)-mu*(c+(.0012 if h else 0))
def ser(r,n): return (r.w*n).groupby(day(r.tx)).sum().reindex(IX,fill_value=0.)
def st(s,a='2018-01-01',b='2025-06-30',txt=None):
    s=s[a:b];m=s.groupby(s.index.to_period('M')).sum();y=len(s)/365.25;t=s.mean()/s.std()*len(s)**.5;tm=m.mean()/m.std()*len(m)**.5;p=max(stats.t.sf(t,len(s)-1),stats.t.sf(tm,len(m)-1));c=s.cumsum();yr=100*s.groupby(s.index.year).sum()
    o=dict(pts=100*s.sum()/y,se=100*s.sum()/y/t if t else 0,t_day=t,t_month=tm,p=p,worst_day=100*s.min(),no5=100*(s.sum()-s.nlargest(5).sum())/y,days=int((s!=0).sum()),idle=int((m==0).sum()),months=len(m),dd=100*(c.cummax()-c).max(),years={str(k):round(v,2) for k,v in yr.items()})
    if txt: print(f"{txt:58s} {o['pts']:6.2f} ({o['se']:.2f}) t {t:5.1f}/{tm:4.1f} p {p:.4f} worst day {o['worst_day']:5.2f} no5 {o['no5']:5.2f} days {o['days']:4d} idle {o['idle']}/{o['months']}",flush=True)
    return o
if __name__=='__main__':
    O={};R={k:get(k) for k in 'ab'};A,B=[R[k][R[k].lag==1].reset_index(drop=True) for k in 'ab'];A0,B0=[R[k][R[k].lag==0].reset_index(drop=True) for k in 'ab'];a0='2021-01-01'
    print('fills',len(A),len(B),'fill days',A.d.nunique(),B.d.nunique(),'set a from',A.d.min().date());na,nb=net(A,'a'),net(B,'b');sa,sb=ser(A,na),ser(B,nb);sp=(sa+sb)/2
    O['T1']=st(sp,txt='T1 pooled');O['T2']=st(sa,a0,txt='T2 contracts 101-250');O['T3']=st(sb,b='2020-01-31',txt='T3 coin pairs 2018 to January 2020')
    ps=sorted((O[k]['p'],k) for k in('T1','T2','T3'));mx=0
    for i,(p,k) in enumerate(ps): mx=max(mx,min(1,p*(3-i)));O[k]['p_holm']=mx
    print('Holm',{k:round(O[k]['p_holm'],4) for k in('T1','T2','T3')});print('years pooled',O['T1']['years'],'\n      a',O['T2']['years'])
    da,db=ser(A,net(A,'a',2)),ser(B,net(B,'b',2));O['T1x2']=st((da+db)/2,txt='T1 double cost');O['T2x2']=st(da,a0,txt='T2 double cost');O['T3x2']=st(db,b='2020-01-31',txt='T3 double cost')
    O['b']=st(sb,txt='b whole period, unhedged');print('      b',O['b']['years']);O['bx2']=st(db,txt='b double cost');O['b2020on']=st(sb,'2020-02-01',txt='b from February 2020')
    h=B[B.m>='2020-02'];O['b_hedged']=st(ser(h,net(h,'b',1,True)),'2020-02-01',txt='b hedged, from February 2020');O['b_hedgedx2']=st(ser(h,net(h,'b',2,True)),'2020-02-01',txt='b hedged, double cost');O['a_unhedged']=st(ser(A,net(A,'a',1,False)),a0,txt='a unhedged')
    bt=B.btcspot.where(B.btcspot.notna(),B.btc).fillna(0);O['btc_same']=st(ser(B,bt-.0025),txt='Bitcoin coin bought at the same moments (.25%)');O['btc_same_T3']=st(ser(B,bt-.0025),b='2020-01-31',txt='  the same, to January 2020');O['b_less_btc']=st(ser(B,nb-(bt-.0025)),txt='b less that Bitcoin');O['b_less_btc_T3']=st(ser(B,nb-(bt-.0025)),b='2020-01-31',txt='  the same, to January 2020')
    for k,r,s in(('a',A,a0),('b',B,'2018-01-01')): O['random_'+k]=st(sum(ser(r,net(r.assign(raw=r[f'rnd{q}'].fillna(0),btc=0),k)) for q in range(5))/5,s,txt=k+' random times, same coins')
    O['old_timing_a']=st(ser(A0,net(A0,'a')),a0,txt='a, old timing (no minute of delay)');O['old_timing_b']=st(ser(B0,net(B0,'b')),txt='b, old timing')
    # guards against flattering fills
    for n,q in(('thin','minute under $5,000'),('miss','30% of winners missed')):
        for k,r,x,s in(('a',A,na,a0),('b',B,nb,'2018-01-01')):
            keep=(r.qv>=5000) if n=='thin' else ((x<0)|(np.random.default_rng(3).random(len(r))>.3));O[f'{n}_{k}']=st(ser(r[keep],x[keep]),s,txt=f'{k} without fills in {q}' if n=='thin' else f'{k}, {q}')
    late=ser(B,net(B,'b',1,col='late').where(B.g<2)-.0015*(B.g==0));O['taker_b']=st(late,txt='b bought at the open after the fill minute');la=ser(A,net(A,'a',1,col='late')-.0018*(A.g==0));O['taker_a']=st(la,a0,txt='a the same')
    top={(m,u[0]) for m,x in json.load(open('/home/user/w/data/r2/intraday/universe.json')).items() for u in x};nw=np.array([(m,s) not in top and m>='2020-02' for m,s in zip(B.m,B.sym)]);O['b_newcoins']=st(ser(B[nw],nb[nw]),'2020-02-01',txt='b, coins outside the old 100, from February 2020')
    print('mean % a fill, a and b:',round(100*na.mean(),2),round(100*nb.mean(),2),'| price gain inside the fill minute',round(100*A['mark'].mean(),2),round(100*B['mark'].mean(),2),'| win share',round((na>0).mean(),2),round((nb>0).mean(),2))
    for k,r,x in(('a',A,na),('b',B,nb)): print('worst fills',k,[(s,str(pd.to_datetime(t,unit='ms'))[:16],round(100*v,1)) for s,t,v in r.assign(v=x).nsmallest(6,'v')[['sym','ts','v']].values]);print('best fills',k,[(s,str(pd.to_datetime(t,unit='ms'))[:16],round(100*v,1),int(q)) for s,t,v,q in r.assign(v=x).nlargest(6,'v')[['sym','ts','v','qv']].values]);print('best days',k,(100*ser(r,x)).nlargest(6).round(2).to_dict())
    mint=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True).mint;O['corr_mint']={k:float(s[mint.index[0]:].corr(mint[:E0])) for k,s in(('a',sa[a0:]),('b',sb),('pooled',sp))};print('link with MINT',O['corr_mint'])
    # minute-level falls inside each month, on minute closes
    for k,r,x in(('a',A,na),('b',B,nb)):
        W=[]
        for m,q in r.assign(v=x).groupby('m'):
            if q.d.nunique()<1 or (q.w*q.v.abs()).sum()<1e-4: continue
            S,Z,t0,_,_=load(k,m);ix={s:i for i,s in enumerate(S)};T=Z.shape[1];cur=np.zeros(T);bo=old(m)[1] if k=='a' else np.ones(T);ex=np.zeros(T)
            for f in q.itertuples():
                t,u=int(f.t),int(f.x);c=ff(Z[ix[f.sym],t:u+1,3])/f.e-1
                if k=='a': c=c-(bo[t:u+1]/bo[min(t+1,u)]-1)*(np.arange(u+1-t)>0)
                c[-1]=f.v;cur[t:u+1]+=f.w*c;cur[u+1:]+=f.w*f.v;ex[t:u]+=f.w
            W.append((round(100*(cur-np.maximum.accumulate(np.maximum(cur,0))).min(),2),m,round(100*ex.max(),1)))
        O['minute_worst_'+k]=sorted(W)[:5];print('worst fall in a month at minute closes',k,sorted(W)[:5],'largest exposure %',max(w[2] for w in W))
    pd.DataFrame(dict(a_contracts_101_250_hedged=sa,b_coin_pairs_unhedged=sb,b_coin_pairs_hedged=ser(h,net(h,'b',1,True)),pooled=sp,old_contracts_1_100=0.)).drop(columns='old_contracts_1_100').rename_axis('date').to_csv(OUT+'daily.csv',float_format='%.8f')
    json.dump(O,open(OUT+'tests.json','w'),indent=1,default=float)
