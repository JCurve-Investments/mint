from fbank import *; import table4
W,mk=get('exam'); N={k:dict(CANDS|CYC3)[k] for k in('X0','X1','D1','D2')}|{k:v for k,v in RIVS.items() if k[:2]=='X1'}|{k:v for k,v in RIVS.items() if k[:2]=='X0'}; O=[]
for w in W:
    for h in range(45):
        M,x=mk(w,h); M.fund=np.full_like(M.fund,.03)
        for q,t in run_(M,x,N).items(): O.append(dict(world=w,h=h,mech=h%3,name=q)|t)
T,A=table4.summary(pd.DataFrame(O)); print(T[['name','str ret','str fall','str vX0','str vX1','ord vX0','ord vX1']].round(2).to_string())
