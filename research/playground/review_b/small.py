"""(a) does the .20 resize zone make F1 a wait? (b) is the world's worst fall/kept measure mechanical? on real prices, own code."""
from past_b import *
q=[p6[j::4] for j in range(4)]; T=[]
for Q in q:
    A,V=book(Q,30,False,False,.15,True,True); B,_=book(Q,30,True,False,.15,True,True); m=np.r_[np.zeros(30),Q[30:]/Q[:-30]-1]; z=np.clip(m/np.maximum(V*30**.5,1e-9),0,1); on=(A>0); on[:1700]=False
    T.append((B[on].mean()/A[on].mean(),z[on].mean(),(z[on]*A[on]).sum()/A[on].sum(),(B[on]<.5*z[on]*A[on]).mean(),(B[on]<.1).mean(),np.corrcoef(B[on]/A[on],z[on])[0,1]))
print('use of F1/unchanged, mean wanted share, weighted wanted, days held < half of wanted, days held < .1, link held-wanted',np.mean(T,0).round(2))
import scipy.stats as st
P={'F1 2020':(1.298,1.986),'F1 2015':(-.512,1.733),'C1 2020':(-1.348,.832),'C1 2015':(.563,1.1),'R1 2020':(.717,.481),'R1 2015':(.909,.541),'S1 2020':(-.301,1.071),'S1 2015':(-.301,.727),'C1S 2020':(-1.04,.797),'C1S 2015':(.459,.949),'CRR 2020':(-.352,.894),'CRR 2015':(1.509,1.194),'F1R 2020':(1.153,1.932),'F1R 2015':(1.836,1.996),'C1P 2020':(.511,.587),'C1P 2015':(.011,.611),'N 2020':(-.662,.245),'N 2015':(-.332,.155)}
D=pd.read_csv('../out/transfer.csv')
for k in D.itertuples():
    if k.name!='6': P[f'{k.name} {k.markets}']=(k.gain,k.err)
def holm(P):
    p={k:2*st.norm.sf(abs(a/b)) for k,(a,b) in P.items()}; o=sorted(p,key=p.get); r=0; out=[]
    for i,k in enumerate(o): r=max(r,min(1,p[k]*(len(o)-i))); out.append((k,round(P[k][0],3),round(P[k][0]/P[k][1],1),f'{p[k]:.1e}',round(r,4)))
    return out
print(len(P),'tests'); [print(x) for x in holm(P)[:8]]
print('Bitcoin past only'); [print(x) for x in holm({k:v for k,v in P.items() if k[-4:].isdigit()})[:4]]
