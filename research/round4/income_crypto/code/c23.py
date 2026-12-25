from t5 import *
PP=P[P.qv>0].pivot_table(index='date',columns='s',values='c');RR=PP.pct_change(fill_method=None);RR=RR.where(RR.abs()<3);FF=F.unstack(0).reindex(index=PP.index,columns=PP.columns).fillna(0);QQ=P.pivot_table(index='date',columns='s',values='qv');HH=P.pivot_table(index='date',columns='s',values='h')
age=pd.DataFrame({s:(PP.index-g[s]).days for s in PP.columns},index=PP.index)
base=((RR-FF).where((age>365)&(QQ.shift(1)>5e6))).drop(columns=['BTCUSDT']).mean(axis=1);bt=(RR-FF).BTCUSDT
def path(s,d0,a=2,b=30,mode='units',hedge='btc',cost=.0015,cb=.0005,stop=None,px=None,hi=None,fu_=None,H=None):
    """daily profit per dollar of first stake; mode units or dollars (constant dollars, reset daily)"""
    ix=PP.index[(PP.index>=d0+pd.Timedelta(days=a))&(PP.index<=d0+pd.Timedelta(days=b))];p=(PP[s] if px is None else px).reindex(ix);h=(HH[s] if hi is None else hi).reindex(ix);f=(FF[s] if fu_ is None else fu_).reindex(ix).fillna(0);hr=(bt if hedge=='btc' else base) if H is None else H
    k=p.notna().values;last=np.flatnonzero(k)
    if len(last)<3 or not k[0]: return None
    ix=ix[:last[-1]+1];p=p[:len(ix)].ffill();h=h[:len(ix)].fillna(p);f=f[:len(ix)];out=np.zeros(len(ix));q=1/p.iloc[0];hh=hr.reindex(ix).fillna(0).values;n1=1.;out[0]=-cost-cb;e0=p.iloc[0]
    for i in range(1,len(ix)):
        if stop and h.iloc[i]>=stop*e0: x=stop*e0*1.05;out[i]=-q*(x-p.iloc[i-1])+q*p.iloc[i-1]*f.iloc[i]+n1*hh[i]-q*x*cost-n1*cb;return pd.Series(out[:i+1],ix[:i+1])
        out[i]=-q*(p.iloc[i]-p.iloc[i-1])+q*p.iloc[i-1]*f.iloc[i]+n1*hh[i];
        if mode=='units': n1*=1+hh[i]
        else: qn=1/p.iloc[i];out[i]-=cost*abs(qn-q)*p.iloc[i]+cb*abs(hh[i]);q=qn
    out[-1]-=q*p.iloc[-1]*cost+n1*cb;return pd.Series(out,ix)
EV=[(s,d) for s,d in g.items() if d>pd.Timestamp('2020-01-31') and d+pd.Timedelta(days=30)<=E and s not in('USDCUSDT','BTCDOMUSDT','DEFIUSDT','FOOTBALLUSDT','BLUEBIRDUSDT','PAXGUSDT','XAUTUSDT')]
def run(ev_,**k):
    T_=[];ps=[]
    for s,d in ev_:
        x=path(s,d,**k)
        if x is not None: T_.append(dict(s=s,d0=d,m=str(d)[:7],net=x.sum(),coin=0.,fund=0.,btc=0.));ps.append(x)
    return pd.DataFrame(T_),ps
if __name__=='__main__':
    R={}
    miss=[(s,(FF[s][d+pd.Timedelta(days=2):d+pd.Timedelta(days=30)]==0).mean()) for s,d in EV];print('share of events without any funding record',np.mean([m[1]>.95 for m in miss]))
    for nm,k in(('units, Bitcoin',{}),('units, old coins',dict(hedge='alt')),('dollars, Bitcoin',dict(mode='dollars')),('dollars, old coins',dict(mode='dollars',hedge='alt')),('units, Bitcoin, out at x2',dict(stop=2.)),('units, old coins, out at x2',dict(stop=2.,hedge='alt')),('dollars, Bitcoin, 60 days',dict(mode='dollars',b=60)),('dollars, old coins, 60 days',dict(mode='dollars',hedge='alt',b=60)),('dollars, old coins, double cost',dict(mode='dollars',hedge='alt',cost=.003,cb=.001))):
        T_,_=run([e for e in EV if e[1]+pd.Timedelta(days=k.get('b',30))<=E],**k);r={}
        for a,b,l in(('2020','2023','2020-22'),('2023','2026','2023-25'),('2020','2026','all')): r[l]={x:y for x,y in cl(T_[(T_.m>=a)&(T_.m<b)]).items() if x in('n','net','se','p','median','won','worst')}
        R[nm]=r;print(nm,'| '.join(f"{l}: {v['net']:.1f} ({v['se']:.1f}) med {v['median']:.0f} won {v['won']:.2f} worst {v['worst']:.0f}" for l,v in r.items()))
    json.dump(clean(R),open(OUT+'t5_cycles.json','w'),indent=1,default=float)
