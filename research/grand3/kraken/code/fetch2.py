"""Trades needed (Amendment 1), day by day in the random order, one call at a time, one a second. usage: fetch.py main|rest <stop, unix time>"""
import json,sys,os,time,numpy as np,pandas as pd
from kr import get,stat
D='/home/user/w/data/r3/kraken/';J=json.load(open('../out/days.json'));B=pd.read_parquet(D+'blocks.parquet');STOP=float(sys.argv[2]);COL='t p q sell limit id'.split()
def win(k,a,b,have):
    """add all trades a <= t < b (minutes) to have=[rows, list of covered (from,to) in seconds]; pages reach further than asked and are kept"""
    s=a*60.
    for u,v in have[1]:
        if u<=s<v: s=v
    while s<b*60:
        r=get(f'Trades?pair={k}&count=1000&since={int(s*1e9)-1}')
        if r is False: raise RuntimeError('failed '+k)
        x=r[[q for q in r if q!='last'][0]] if r else [];have[0]+=[(float(v[2]),float(v[0]),float(v[1]),v[3]=='s',v[4]=='l',v[6]) for v in x]
        e=x[-1][2]+1e-6 if len(x)>=1000 else 9e9
        if have[1] and abs(have[1][-1][1]-s)<1e-3: have[1][-1]=(have[1][-1][0],e)
        else: have[1].append((s,e))
        s=e
def later(k,rows_have,z,a):
    """after the last touch: page by page up to 260 minutes, but stop once a finished minute closed at or above the highest price any order can refer to (every exit is then reached), 15 minutes more for the sale"""
    x=pd.DataFrame(rows_have[0],columns=COL);H=x.p[(x.t>=(z[0]-23)*60)&(x.t<(z[-1]+1)*60)].max();end=int(z[-1])+261;m=int(z[-1])+1
    while m<end:
        m=min(m+20,end);win(k,a,m,rows_have);x=pd.DataFrame(rows_have[0],columns=COL);y=x[(x.t>=(z[-1]+1)*60)&(x.t<m*60)].sort_values('t');c=y.p.groupby((y.t//60).astype(int)).last();u=c[c>=H]
        if len(u) and m<end: end=min(end,int(u.index[0])+16)
        cov=max([v for q,v in rows_have[1] if q<=m*60+1]+[0])
        m=max(m,min(end,int(min(cov,9e9)//60)))
def touch(rows,a,b):
    x=pd.DataFrame(rows,columns=COL);m=(x.t//60).astype(int);ix=np.arange(a-23,b+7);g=x.groupby(m).p;lo=g.min().reindex(ix);hi=g.max().reindex(ix).rolling(23,min_periods=1).max();z=ix[(lo<=.9205*hi).values&(ix>=a)];return z
if __name__=='__main__':
    if sys.argv[1]=='main':
        os.makedirs(D+'t',exist_ok=True)
        for d in J['order']:
            f=D+f't/{d}.parquet'
            if os.path.exists(f): continue
            if time.time()>STOP: print('clock',flush=True);break
            c0=stat['calls'];T0=time.time();q=B[B.day==d];A=[];nl=0;some=set(q.block[(q.dip<=-.04)|q.dip.isna()])
            for k,y in q.groupby('k',sort=False):
                btc=y.ws.iloc[0]=='XBT/USD';h=[[],[]];need=(y.dip<=-.04)|y.dip.isna()
                for r,n in zip(y.itertuples(),need):
                    if not(n or btc) or (btc and not n and r.block not in some): continue
                    win(k,r.a-(23 if n else 2),r.b+7,h)
                    if n and h[0]:
                        z=touch(h[0],r.a,r.b)
                        if len(z): later(k,h,z,r.a);nl+=1
                if h[0]: x=pd.DataFrame(h[0],columns=COL);x['k']=k;A.append(x)
            if not A: x=pd.DataFrame(dict(zip(COL,[np.zeros(0),np.zeros(0),np.zeros(0),np.zeros(0,bool),np.zeros(0,bool),np.zeros(0,int)])));x['k']=pd.Series([],dtype=str);A=[x]
            x=pd.concat(A).drop_duplicates(['k','id','t','p','q']).sort_values(['k','t','id'],kind='stable');x['k']=x.k.astype('category');x.to_parquet(f+'.tmp');os.rename(f+'.tmp',f);print(d,'trades',len(x),'calls',stat['calls']-c0,'later',nl,'sec',round(time.time()-T0),stat,flush=True)
    else:
        done=[d for d in J['order'] if os.path.exists(D+f't/{d}.parquet')];z=B[B.day.isin(done)&(B.dip>-.04)].sample(frac=1,random_state=11);O=json.load(open('../out/leftout.json')) if os.path.exists('../out/leftout.json') else []
        for r in z.iloc[len(O):].itertuples():
            if time.time()>STOP: break
            h=[[],[]];win(r.k,r.a-23,r.b+1,h);t=touch(h[0],r.a,r.b) if h[0] else [];O.append(dict(day=r.day,k=r.k,a=r.a,b=r.b,dip=r.dip,touch=[int(v) for v in t]));json.dump(O,open('../out/leftout.json','w'))
        print('left out sampled',len(O),'of',len(z),'touched',sum(bool(o['touch']) for o in O),stat,flush=True)
