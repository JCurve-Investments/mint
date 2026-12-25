import sys,os,json;sys.dont_write_bytecode=True;os.environ['E8_RAW']='/tmp/e8/raw';sys.path.insert(0,'/home/user/mint/research/refine/bench')
from dd import *
from stake import S,rate
from scipy.stats import t as T
OUT='/home/user/mint/research/round4/income_crypto/out/';O='/tmp/e8/raw/r4_income_crypto/';E=pd.Timestamp('2025-06-30')
M=real();c=pd.Series(np.maximum(M.ir,0),M.days)
def L(f): d=pd.read_parquet('/tmp/e8/raw/income/'+f+'.parquet');d['date']=pd.to_datetime(d.date);assert d.date.max()<=E;return d
P,C=L('perp'),L('coins');fu=pd.read_parquet('/tmp/e8/raw/income/funding.parquet');fu['date']=pd.to_datetime(fu.t-60,unit='s').dt.floor('D')   # a payment at 00:00 belongs to the day before
assert fu.date.max()<=E
F=fu.groupby(['s','date']).f.sum()
def frame(s):
    a=P[P.s==s+'USDT'].set_index('date');b=C[C.s==s+'USDT'].set_index('date');x=pd.DataFrame(dict(pc=a.c,ph=a.h,sc=b.c)).dropna();x['f']=F.get(s+'USDT',pd.Series(dtype=float)).reindex(x.index);x=x.dropna();return x
def pair(x,st,w=.75,cost=.0015,lo=.15,hi=.50,mint=0.,extra=None):
    """daily return on the pair's money. st yearly staking reward (Series), mint interest share earned by the margin"""
    n=len(x);pc,ph,sc,f=x.pc.values,x.ph.values,x.sc.values,x.f.values;r=st.reindex(x.index).values/365;cr=c.reindex(x.index).fillna(0).values
    u=w/sc[0];q=u;eq=1.;m=1-w;out=np.zeros(n);prev=1.;cst=2*w*cost;m-=cst;k=0;low=9
    for i in range(1,n):
        m+=-q*(pc[i]-pc[i-1])+q*pc[i-1]*f[i]+max(m,0)*cr[i]*mint;low=min(low,(m-q*max(ph[i]-pc[i],0))/(q*ph[i]))
        u*=1+r[i];e=u*sc[i]+m;ra=m/(q*pc[i])
        if ra<lo or ra>hi:
            un=w*e/sc[i];m-=cost*(abs(un-u)*sc[i]+abs(un-q)*pc[i]);m+=(u-un)*sc[i];u=un;q=un;k+=1
        elif u/q-1>.02: d=u-q;m+=d*sc[i]*(1-cost);u=q
        e=u*sc[i]+m;out[i]=e/prev-1;prev=e
    return pd.Series(out,x.index),k,low
def st_of(s,ix,half=1.): return pd.Series([half*rate(s,d.year) for d in ix],ix)
def stat(d,a='2022-01-01',b='2025-06-30',L=91):
    d=d[a:b];n=len(d)//L;v=d.values[-n*L:].reshape(n,L).mean(1);m=36500*d.mean();se=36500*v.std(ddof=1)/n**.5;return dict(extra=float(m),se=float(se),p=float(T.sf(m/se,n-1)),swing=float(100*d.std()*365**.5),fall=float(100*mdd(d+c.reindex(d.index).fillna(0))))
if __name__=='__main__':
    ls=pd.read_parquet(O+'lst.parquet');ls['date']=pd.to_datetime(ls.t,unit='ms').dt.floor('D');ls=ls.groupby(['s','date']).c.last().unstack(0)
    R={}
    for s,k,a in(('ETH','WBETHETH','2023-06-01'),('SOL','BNSOLSOL','2024-11-01')):
        z=ls[k].dropna()[a:];yr=(z.index[-1]-z.index[0]).days/365;g=100*np.log(z.iloc[-7:].median()/z.iloc[:7].median())/yr;R['measured '+k]=float(g);print(k,'measured reward % a year',round(g,2),'table',[100*rate(s,y) for y in(2023,2024,2025)])
    B={}
    def book(ss,half=1.,**kw):
        o=[]
        for s in ss: x=frame(s)['2022-01-01':];r,k,low=pair(x,st_of(s,x.index,half),**kw);o.append(r-c.reindex(r.index).fillna(0));B[s]=(k,low)
        return pd.concat(o,axis=1).mean(axis=1)
    m=book(['ETH','SOL']);R['main']=stat(m);print('MAIN ETH+SOL',R['main'],B)
    for nm,kw in(('no reward',dict(half=0.)),('half reward',dict(half=.5)),('double cost',dict(cost=.003)),('margin earns T-bills',dict(mint=1.))): q=book(['ETH','SOL'],**kw);R[nm]=stat(q);print(nm,R[nm])
    for s in('ETH','SOL'): q=book([s]);R[s]=stat(q);print(s,R[s]);print('  no reward',stat(book([s],half=0.))['extra'])
    for y in range(2022,2026): print(y,'%.1f'%(36500*m[str(y)].mean()),'T-bills %.1f'%(36500*c[str(y)].mean()));R[str(y)]=float(36500*m[str(y)].mean())
    # pass-through over coins
    t=[]
    for s in S:
        x=frame(s)['2022-01-01':]
        if len(x)<900: print('short',s,len(x))
        f=36500*x.f;st=100*st_of(s,x.index);b=stat(book([s]));t.append(dict(s=s,n=len(x),funding=f.mean(),reward=st.mean(),extra=b['extra'],extra_se=b['se'],fall=b['fall'],resets=B[s][0],lowest_margin=B[s][1]))
    t=pd.DataFrame(t).set_index('s');print(t.round(2).to_string());import numpy.linalg as LA
    X=np.column_stack([np.ones(len(t)),t.reward]);bb,*_=LA.lstsq(X,t.funding.values,rcond=None);u=t.funding-X@bb;V=LA.inv(X.T@X);se=np.sqrt(np.diag(V@(X.T*u.values**2@X)@V)*len(t)/(len(t)-2));print('slope funding on reward',bb,se);R['slope']=[float(bb[1]),float(se[1])];R['coins']=t.round(3).reset_index().to_dict('records')
    # by time clusters: slope per quarter
    qs=[]
    al={s:36500*frame(s).f['2022-01-01':] for s in S};A=pd.DataFrame(al);A['q']=A.index.to_period('Q')
    for q,g in A.groupby('q'):
        g=g.drop(columns='q').mean().dropna();rw=np.array([100*rate(s,q.year) for s in g.index]);qs.append(np.polyfit(rw,g.values,1)[0])
    print('slope by quarter mean %.2f se %.2f'%(np.mean(qs),np.std(qs,ddof=1)/len(qs)**.5));R['slope_q']=[float(np.mean(qs)),float(np.std(qs,ddof=1)/len(qs)**.5)]
    al=book(list(S));R['all13']=stat(al);print('all 13 coins',R['all13'])
    m.to_csv(O+'t2_main.csv');json.dump(clean(R),open(OUT+'t2.json','w'),indent=1)
    # controls
    x=frame('ETH')['2022-01-01':];z=x.copy();h=len(x)//2;z.iloc[h:,:3]*=np.random.default_rng(1).lognormal(0,.3,(len(x)-h,1));a,b=pair(x,st_of('ETH',x.index))[0],pair(z,st_of('ETH',x.index))[0];print('scrambled future, earlier part equal:',np.allclose(a[:h],b[:h]))
    rg=np.random.default_rng(2);n=len(m)//91;v=(m-m.mean()).values[-n*91:].reshape(n,91).mean(1)
    for pl in(0,2,4): print('planted',pl,'found',np.mean([T.sf((w:=rg.choice(v,n)+pl/36500).mean()/(w.std(ddof=1)/n**.5),n-1)<.05 for _ in range(2000)]))
