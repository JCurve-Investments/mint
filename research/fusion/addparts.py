"""E1 with one part taken out, development worlds: return, typical fall, and against a smaller E1 at the same typical fall"""
from fbank import *; import scen,table4
E=dict(CANDS['H2']); P={'E1':{},'one length':dict(looks=(30,)),'no gentler entry':dict(G=0.),'fixed size':dict(vol=0.),'no brake':dict(brake=9.),'no 200-day rule':dict(ma=0.),'no crash orders':dict(crash=0.),'no gold':dict(nog=True),'no trend signal':dict(sig=0.),'two homes':dict(home=.5),'all in funds':dict(home=0.)}
S=[.85,.7,.55,.4]; O=[]
for w in scen.WORLDS:
    for h in range(28):
        M,x=scen.make(w,h,33001); c={}
        for n,z in list(P.items())+[(f'k{k}',dict(k=k)) for k in S+[1.3]]: r=account(M,x,E|z,c)[0][S0:]; O.append((w,h,n,float(cagr(r)),float(fall(r)),float(cagr(M.ir[S0:]))))
D=pd.DataFrame(O,columns='world h name ret fall tb'.split()); G=D.groupby(['world','name']).agg(ret=('ret','mean'),fall=('fall','median'),tb=('tb','mean')).reset_index(); o=[]
for w,g in G.groupby('world'):
    g=g.set_index('name'); K=['E1']+[f'k{k}' for k in S+[1.3]]; F_=np.r_[0,g.fall[K]]; R=np.r_[g.tb['E1'],g.ret[K]]
    for n in P: o.append((w[0]=='o',n,g.ret[n]-g.ret['E1'],g.fall[n]-g.fall['E1'],g.ret[n]-table4.at(g.fall[n],F_,R)))
T=pd.DataFrame(o,columns=['ordinary','part','return','fall','same fall']); se=lambda x:x.std()/len(x)**.5; print(T.groupby(['ordinary','part'],sort=False).agg({'return':'mean','fall':'mean','same fall':['mean',se]}).round(2).to_string()); T.groupby(['ordinary','part'],sort=False).mean().to_csv('out/parts_E1_worlds.csv',float_format='%.3f')
