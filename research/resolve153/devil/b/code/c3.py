"""C3: the news rules with the team's trade engine (the thing under test), my own veto, and stored votes that are better than the blind reading by a known amount."""
import sys;sys.path[:0]=['/tmp/work/news','/home/user/mint/research/resolve153']
import numpy as np,pandas as pd,res
from trades import *
r=pd.read_parquet(f"{RAW}/r153_news/ev_ai.parquet");T=pd.read_parquet(f"{RAW}/r153_news/ev_titles.parquet",columns=['i','n_votes','n_up','side'])
r['nv'],r['nu'],r['lib']=T.n_votes.values,T.n_up.values,T.side.values;assert (r.i.values==T.i.values).all()
def veto(ai,q):
    """decision.py past_events_disagree: at least 3 similar events with a clear move, at most a third the AI's way -> the library call stays"""
    ag=np.where(ai>0,q.nu,q.nv-q.nu)/np.maximum(q.nv,1);return np.where((q.nv>=3)&(ag<=1/3),q['lib'],ai).astype(int)
R=r[r.ai.notna()].sort_values('i').reset_index(drop=True);print('my veto equals theirs',(veto(R.ai.values,R)==R.side.values).mean(),'vetoed',((veto(R.ai.values,R)!=R.ai.values)).mean())
S0,S1=span(r)
al=lambda x:x[(x.f!='B4')&~x.old&(x.prob>=.55)&(x.side!=0)].reset_index(drop=True)
RULE={'FOLLOW-0':(lambda x:x,'follow'),'FOLLOW-R2':(lambda x:x,'end'),'FOLLOW-R5':(lambda x:x,'notarget'),'FOLLOW-R3':(lambda x:x[x.age<=60],'follow'),'LIVE-A':(al,'ride'),'LIVE-B':(al,'confirm'),'LIVE-D':(al,'adaptive')}
def go(nm,x):
    f,k=RULE[nm];q=f(x);q=q[q.side!=0].reset_index(drop=True);t=rules(q,k);a=[account(t,S0,S1,cm=c)[0] for c in (0.,1.,2.)];n,_,_=res.stream(a[1]);M=b.mint()['best'].reindex(n.index);g=b.gain(M,n,B=1500);return g['gain'],g['lo'],g['hi'],t.net.mean(),len(t)
g=np.random.default_rng(8500030);good=np.sign(R.d1.fillna(0).values)
base=np.average(R.ai.values==good);print('blind reading right %.1f%%'%(100*base))
for nm in RULE:
    for ex in (0,.02,.04,.06,.08,.12):
        O=[]
        for s in range(1 if ex==0 else 4):
            ai=R.ai.values.astype(int).copy();wrong=np.flatnonzero((ai!=good)&(good!=0));k=g.choice(wrong,int(ex*len(ai)),replace=False) if ex else [];ai[k]*=-1;x=R.copy();x['side']=veto(ai,x);O.append(go(nm,x))
        O=np.array(O).mean(0);print(f"{nm:10s} votes right {100*(base+ex):.0f}%  gain {O[0]:+.2f} [{O[1]:+.2f},{O[2]:+.2f}] net a trade {O[3]:+.3f}% n {O[4]:.0f}",flush=True)
        if O[1]>0:break
for nm in ('FOLLOW-0','FOLLOW-R2','LIVE-A'):
    x=R.copy();x['side']=x.ai.astype(int);print('no veto',nm,np.round(go(nm,x),2))
# needed accuracy when the reader is right more often on large moves (as the blind reading is)
y=(R.d1/R.sigma).abs();hit=(R.ai.values==good);print('blind reading right on the small and the large half of moves',round(hit[y<y.median()].mean(),3),round(hit[y>=y.median()].mean(),3))
