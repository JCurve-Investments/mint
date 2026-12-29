"""python3 -B fbank.py <bank> <histories> <part> <parts> <set> -> /tmp/fu/<bank>_<set>_<part>.pkl : every measure, by history. banks: train, dev, exam, adv"""
from rules4 import *; from rules4 import _r; import os,pickle,json
def get(b):
    if b in('train','dev'): import scen; k=dict(train=31001,dev=32001)[b]; return scen.WORLDS,lambda w,h:scen.make(w,h,k)
    if b=='exam': sys.path.insert(0,'/home/user/exam3'); import exam3; return list(exam3.WORLDS),exam3.make
    if b=='exam4': sys.path.insert(0,'/home/user/exam4'); import exam4; return list(exam4.WORLDS),exam4.make
    if b=='adv': sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/adversary'); import adversary; return list(adversary.WORLDS),adversary.make
def sets(n):
    base=CANDS|RIVS
    if n=='c1': return base|{k:None for k in OLD}
    if n=='c2': return {k:CANDS[k] for k in('X0','X1')}|CYC2|RIVS
    if n=='c3': return {k:CANDS[k] for k in('X0','X1')}|CYC3|{f'D1k{int(100*k)}':dict(_r,k=k) for k in(.7,.55,.4)}|RIVS|{k:None for k in OLD}
    if n=='final': return {k:CANDS[k] for k in('X0','X1','H5')}|{k:CYC3[k] for k in('D1','D2','D3','D4')}|{f'D1k{int(100*k)}':dict(_r,k=k) for k in(.7,.55,.4,.25,.1)}|RIVS|{k:None for k in OLD}
    if n=='e1': return {k:CANDS[k] for k in('X0','X1')}|{'E1':CANDS['H2'],'E2':CANDS['H5'],'E0':dict(CANDS['H2'],G=0.),'half size':dict(CANDS['H2'],k=.5)}
    if n=='final2': return {k:CANDS[k] for k in('X0','X1')}|{'E1':CANDS['H2'],'E0':dict(CANDS['H2'],G=0.),'E2':CANDS['H5'],'D2':CYC3['D2']}|{f'E1k{int(100*k)}':dict(CANDS['H2'],k=k) for k in(.85,.7,.55,.4,.3,.2,.1,.05)}|RIVS|{k:None for k in OLD}
    import cyc; return {k:v for k,v in (cyc.SETS[n]).items()}
def tops(h,P):
    w=(h>.001).astype(int); d=np.diff(np.r_[0,w,0]); return [(a,b,P[b-1 if b>=len(P) else b]/P[a]) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if b>S0+2]
def run_(M,x,N):
    c={}; c3={}; P=M.p[::24]; m=P[1:]/P[:-1]-1; ir=M.ir[S0:]; ep=None; out={}
    for q,s in N.items():
        if s is None:
            v=OLD[q]
            if v=='1': r=run.one(M,x,'1',{},c3)[0]; hold=None
            else: r,hold=one3(M,x,v,{},c3); hold=hold*.5*(.6 if v=='3' else 1.)
            low=np.minimum(r,0); e=dict(cost=np.nan,exch=np.nan,use=np.nan,closed=np.nan)
        else: r,low,e=account(M,x,s,c); hold=e['hold']
        t=tidy(r[S0:],low[S0:],ir,e)
        if ep is None:
            h=account(M,x,dict(G=0.),c)[2]['hold']; g=100*h*m; d=np.diff(np.r_[0,(h>.001).astype(int),0]); ep=[(a,b) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if a>=S0-5 and g[a:b].sum()>4]; eb=sum(g[a:b].sum() for a,b in ep)
        t['topb']=eb; t['topo']=sum(100*(hold*m)[a:b].sum() for a,b in ep) if hold is not None else np.nan; out[q]=t
    r=np.diff(np.log(P[S0:])); g=M.g.values; out['Bitcoin']=dict(ret=100*np.expm1(r.mean()*365),fall=float(fall(np.expm1(r)))); out['T-bills']=dict(ret=float(cagr(ir)),fall=0.); return out
if __name__=='__main__':
    b,n,p,k,sn=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; W,mk=get(b); N=sets(sn); os.makedirs('/tmp/fu',exist_ok=True); O=[]
    for w,h in [(w,h) for w in W for h in range(n)][p::k]:
        M,x=mk(w,h)
        for q,t in run_(M,x,N).items(): O.append(dict(world=w,h=h,mech=h%(3 if b[:4]=='exam' else 4),name=q)|t)
    pd.DataFrame(O).to_pickle(f'/tmp/fu/{b}_{sn}_{p}.pkl')
