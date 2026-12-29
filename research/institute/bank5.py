"""python3 -B bank5.py <bank> <histories> <part> <parts> <set> -> /tmp/in/<bank>_<set>_<part>.pkl"""
from rules5 import *; import os,pickle
import cyc5
def get(b):
    if b=='train': import scen; return scen.WORLDS,lambda w,h:scen.make(w,h,41001)
    if b=='adv': sys.path.insert(0,'/home/user/mint/research/fusion/adversary'); import adversary; return list(adversary.WORLDS),adversary.make
    n={'x3':'exam3','x4':'exam4','x5':'exam5'}[b]; sys.path.insert(0,'/home/user/'+n); m=__import__(n); return list(m.WORLDS),m.make
if __name__=='__main__':
    b,n,p,k,sn=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; off=int(sys.argv[6]) if len(sys.argv)>6 else 0; W,mk=get(b); N=cyc5.SETS[sn]; os.makedirs('/tmp/in',exist_ok=True); O=[]
    for w,h in [(w,h) for w in W for h in range(off,off+n)][p::k]:
        M,x=mk(w,h); sh={}; ir=M.ir[S0:]; ep=None; P=M.p[::24]; m=P[1:]/P[:-1]-1
        for q,c in N.items():
            r,low,e=acc5(M,x,c,sh); t=tidy(r[S0:],low[S0:],ir,e)
            if ep is None:
                H=acc5(M,x,{},sh)[2]['hold']; g=100*H*m; d=np.diff(np.r_[0,(H>.001).astype(int),0]); ep=[(a,z) for a,z in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if a>=S0-5 and g[a:z].sum()>4]; eb=sum(g[a:z].sum() for a,z in ep)
            t['topb']=eb; t['topo']=sum(100*(e['hold']*m)[a:z].sum() for a,z in ep); O.append(dict(bank=b,world=w,h=h,mech=h%(3 if b!='train' else 4),name=q)|t)
        O.append(dict(bank=b,world=w,h=h,mech=0,name='T',ret=float(cagr(ir)),fall=0.,infall=0.,sw=0.))
    pd.DataFrame(O).to_pickle(f'/tmp/in/{b}_{sn}_{p}.pkl')
