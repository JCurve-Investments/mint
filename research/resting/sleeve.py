"""RESTING-1: MINT funding pair, always on, in the CARRY-2 simulator (needs carry2.py and data from claude/project-thread-ee9zkn in $CARRY)."""
import os,importlib.util,numpy as np,pandas as pd,sys
sp=importlib.util.spec_from_file_location("carry2",os.environ.get("CARRY","/tmp/w/hc")+"/carry2.py"); C2=importlib.util.module_from_spec(sp); sp.loader.exec_module(C2); C2.STORE=os.environ.get("CARRY","/tmp/w/hc")+"/store"
D=C2.load(); LOW=.3541951600275804; H=C2.H_IN,C2.H_OUT
def run(f=LOW,band=.10,costs=None,always=True,cm=1.):
    """always-on pair as in MINT: returns daily frame with traded notional share (of sleeve equity), sign of resize"""
    S=C2.ffill(D[0]);P=C2.ffill(D[1]);fz=np.nan_to_num(D[4])*f; c=costs if costs is not None else .0054
    E=1.;q=None;R=[]
    for t in range(1,C2.N):
        d=C2.DAYS[t]
        if d<C2.START: continue
        s0=S[t-1];tr=0.;sg=0
        if q is None: q=.75*E/s0;tr=.75;sg=1
        elif abs(q*s0/(.75*E)-1)>band: nq=.75*E/s0;tr=abs(nq-q)*s0/E;sg=int(np.sign(nq-q));q=nq
        pn=q*((S[t]-s0)-(P[t]-P[t-1]))+q*P[t-1]*fz[t];k=tr*E*c*cm;E1=E+pn-k;R.append((pd.Timestamp(d),E1/E-1,tr,sg,q*s0/E));E=E1
    return pd.DataFrame(R,columns="d r tr sg lev".split()).set_index("d")
if __name__=="__main__":
    for b in (.1,.15,.2,.3): x=run(band=b); print(b,"resizes",(x.sg!=0).sum(),"turnover a year",x.tr.sum()/5,"cost/yr",x.tr.sum()/5*.54,"lev range",x.lev.min(),x.lev.max(),"r",36500*x.r.mean())
    x=run(); print(x[x.sg!=0].groupby(lambda i:i.year).tr.agg(["size","sum"])); print(x[x.sg!=0].sg.value_counts())
    D_=list(D);D_[4]=D[4]*LOW;C2.H_IN,C2.H_OUT=1e9,0.;r=C2.simulate(tuple(D_),c1=True);print("theirs",36500*np.mean([v["cost"] for v in r]),36500*np.mean([v["ret"] for v in r]))
