"""Rival of the profitability standard: X1 with only the Bitcoin half smaller. 60 new histories a world"""
from b_sim import *; from c_decomp import cg,fl,se
import pandas as pd
KB=(1.,.9,.8,.7,.6,.45,.3,0.); O=[]
for w in exam4.WORLDS:
    q=[]
    for h in range(150,210):
        M,x=exam4.make(w,h); c={}; inp(M,x,c); k0=[k for k in c if k[0]=='B'][0]; wb,vb=c[k0]; ir=M.ir[S0:]; row=[]
        for k in KB:
            c2={a:b for a,b in c.items() if a!=k0}; c2[k0]=(wb*k,vb); r=account(M,x,{},c2)[0][S0:]; row.append((cg(r),fl(r),(r-ir).std()))
        r=account(M,x,dict(looks=T5),{})[0][S0:]; row.append((cg(r),fl(r),(r-ir).std())); q.append(row)
    q=np.array(q); R=q[:,:,0].mean(0); F=np.median(q[:,:,1],0); S=q[:,:,2].mean(0); 
    def at(x,f,r): i=np.argsort(f); return np.interp(x,f[i],r[i])
    O.append((w,R[-1]-at(F[-1],F[:-1],R[:-1]),R[-1]-at(S[-1],S[:-1],R[:-1]),R[-1]-R[0],F[-1]-F[0]))
D=pd.DataFrame(O,columns='w fall swing raw df'.split()); s=D[D.w.str[0]!='o']; print('E1 against X1 with a smaller Bitcoin half: same fall',round(s.fall.mean(),2),round(se(s.fall),2),(s.fall>0).sum(),'same swing',round(s.swing.mean(),2),round(se(s.swing),2)); print(D[D.w.str[0]=='o'].round(2).to_string()); print(s.sort_values('fall').round(2).head(4).to_string())
