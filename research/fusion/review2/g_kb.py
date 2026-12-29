"""The stricter rival again, 150 new histories a world, by mechanism; and on real history"""
from b_sim import *; from c_decomp import cg,fl,se
import pandas as pd
KB=(1.,.95,.9,.85,.8,.7,.6,.45,.3,0.); O=[]
def at(x,f,r): i=np.argsort(f); return np.interp(x,f[i],r[i])
for w in exam4.WORLDS:
    q=[]
    for h in range(150,300):
        M,x=exam4.make(w,h); c={}; inp(M,x,c); k0=[k for k in c if k[0]=='B'][0]; wb,vb=c[k0]; ir=M.ir[S0:]; row=[]
        for k in KB: c2={a:b for a,b in c.items() if a!=k0}; c2[k0]=(wb*k,vb); r=account(M,x,{},c2)[0][S0:]; row.append((cg(r),fl(r),(r-ir).std()))
        r=account(M,x,dict(looks=T5),{})[0][S0:]; row.append((cg(r),fl(r),(r-ir).std())); q.append(row)
    q=np.array(q)
    for m in(None,0,1,2):
        z=q if m is None else q[m::3]; R=z[:,:,0].mean(0); F=np.median(z[:,:,1],0); S=z[:,:,2].mean(0); P9=np.quantile(z[:,:,1],.9,axis=0); O.append((w,'all' if m is None else 'SNT'[m],R[-1]-at(F[-1],F[:-1],R[:-1]),R[-1]-at(S[-1],S[:-1],R[:-1]),R[-1]-at(P9[-1],P9[:-1],R[:-1])))
D=pd.DataFrame(O,columns='w mech fall swing p90'.split()); D.to_csv('kb_rival.csv',index=False,float_format='%.3f')
for m,g in D.groupby('mech'):
    s=g[g.w.str[0]!='o']; print(m,{k:f'{s[k].mean():+.2f} ({se(s[k]):.2f}) {(s[k]>0).sum()}/26, ord {g[g.w.str[0]=="o"][k].mean():+.2f}' for k in('fall','swing','p90')})
import d_past as d
print('past: E1 against X1 with a smaller Bitcoin half of the same swing; mean of six shifts')
for a in('2015-10-01','2020-01-01'):
    o=d.win(a); c=d.IR[o]; v=[]
    for s in range(6):
        wx,we=[np.mean([d.hourly((s+6*j)%24,d.SETS[k]) for j in range(4)],0) for k in('X1','E1')]; e=d.run(we)[0][o]; lo,hi=.3,1.1
        for _ in range(18):
            k=(lo+hi)/2; r=d.run(wx*k)[0][o]; lo,hi=(k,hi) if (r-c).std()<(e-c).std() else (lo,k)
        v.append((d.cg(e)-d.cg(r),d.fall(r)-d.fall(e),k))
    print(a,'return',np.mean(v,0).round(2),'by shift',np.round(v,2).tolist())
