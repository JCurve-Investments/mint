import sys; sys.path.insert(0,'/tmp/work/devil2')
from skill_v1 import *
FF={c:fc(d) for c,d in DD.items()}
def run(trend,cost,n,cap=9,step=0):
    P={}; T=0
    for c in C:
        d=DD[c]; s=(.4/np.sqrt(FF[c][n]*365)).clip(upper=cap)
        if trend: s=s*(d.c.shift(1)/d.c.shift(31)>1)
        s=s['2022-04-01':].fillna(0); h=np.zeros(len(s));p=0.
        for i,v in enumerate(s.values):
            if abs(v-p)>step or (v==0 and p>0): p=v
            h[i]=p
        h=pd.Series(h,s.index); tr=h.diff().abs().fillna(0); T+=tr.mean()*365/9/h.mean(); P[c]=h*d.r.reindex(h.index)-tr*cost
    q=pd.DataFrame(P).mean(axis=1); return q*(.1/(q.std()*365**.5)),T
rng=np.random.default_rng(1)
for trend in (0,1):
  for cap,step in ((9,0),(.85,.2)):
    for cost in (0,.0015):
        b,tb=run(trend,cost,'today_d20',cap,step); o=[]
        for n in ('d5','h20','h5','h3','har'):
            q,t=run(trend,cost,n,cap,step); a=(q-b).values; c_=np.r_[0,np.cumsum(a)]; i=rng.integers(0,len(a)-90,(4000,len(a)//91)); se=((c_[i+91]-c_[i]).sum(1)/(len(a)//91*91)).std()*36500
            o.append(f"{n} {a.mean()*36500:+.2f}({se:.2f}) turn {t:.0f}")
        print('trend' if trend else 'long',cap,step,'cost',cost,'base turn %.0f'%tb,' | '.join(o))
