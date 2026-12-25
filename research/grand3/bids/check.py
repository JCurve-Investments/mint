"""Checks on Polymarket: do payouts agree with last prices; plain recount of rule N on a sample of markets."""
import numpy as np,pandas as pd,json,math
import eng
z=np.load(eng.MY+'poly_use.npz');g,ts,p,n,y=[z[c] for c in('g','ts','p','n','y')];st=np.searchsorted(g,np.arange(g.max()+2));m=pd.read_parquet('/home/user/w/data/r3/bids/poly/markets2.parquet');out={}
h=np.flatnonzero(np.diff(st)>0);lp=p[st[h+1]-1];v=m.v.values[h];r=pd.cut(lp,[-1,1,3,10,30,70,90,97,99,101]);t=pd.DataFrame(dict(b=r,v=v,lp=lp)).groupby('b',observed=True).agg(n=('v','size'),paid=('v','mean'),price=('lp','mean')).round(3);print(t.to_string());out['last price against payout']=t.reset_index().astype(str).to_dict('records')
q=pd.concat([pd.read_parquet(eng.MY+f'poly_yn_{x}.parquet') for x in 'AB']);rng=np.random.default_rng(8);yn=np.flatnonzero(m.yn.values&m.use.values&(np.r_[np.diff(st),np.zeros(len(m)-len(st)+1)]>0));S=np.union1d(rng.choice(yn,250,replace=False),rng.choice(q.g.unique().astype(int),120,replace=False));mine=set()
for i in S:
    a,b=st[i],st[i+1];T=[(float(ts[k]),round(float(p[k]),4),float(n[k]),bool(y[k])) for k in range(a,b) if 0<round(float(p[k]),4)<100 and n[k]>0]
    if not T: continue
    end=pd.Timestamp(m.nday[i]).timestamp()+18*3600;h=math.floor(T[0][0]/3600)*3600+3600
    while h+3600<=end:
        past=[x for x in T if x[0]<h]
        if past and past[-1][0]>=h-86400:
            od=[];pr=None
            for x in past:
                if pr and x[3]==pr[3] and x[0]-pr[0]<=1: od[-1]=x[1]
                else: od.append(x[1])
                pr=x
            fair=min(100-float(np.median(od[-5:])),100-past[-1][1]);bid=math.floor(fair-40+1e-9)
            if bid>=1:
                F=[x for x in T if h+1<=x[0]<h+3600 and x[3] and 100-x[1]<bid-1e-9]
                if F: mine.add((int(i),int(h),bid,round(min(100,.5*sum(x[2] for x in F)),2)))
        h+=3600
        if h>T[-1][0]+90000: break
th=set((int(a),int(b),int(c),round(float(d),2)) for a,b,c,d in zip(q.g,q.h,q.bid,q.s) if int(a) in set(S.tolist()));k=lambda s:{x[:3] for x in s};out['recount']=dict(markets=len(S),plain=len(mine),engine=len(th),same=len(k(mine)&k(th)),size_differs=len(k(mine)&k(th))-len({x for x in mine if any(x[:3]==w[:3] and abs(x[3]-w[3])<.05 for w in th)}));print(out['recount']);json.dump(out,open('out/check.json','w'),indent=1,default=str)
