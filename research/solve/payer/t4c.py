"""Why does D2 miss at the 14% plan? Parts out, links out, and the reward an ideal partner would need"""
from t4b import *
rows=[]
def show(n=2): print(pd.DataFrame(rows[-n:])[['tag','by','mint','fall','fall20','lose','c','sh','bd','R']].to_string(index=False,header=False),flush=True)
for plan in(.14,.10):
    W=World(plan); A,sc,i=cats(W.S,W.ev,W.S['f']); SH=eng(W,fe,Rs,ss,z[1],ll); BD=eng(W,fg,.20,gs,z[2]); mu=2.0; C=A+lev(mu); print('plan',plan)
    for tag,use in dict(D2=(1,1,1),no_shares=(1,0,1),no_bonds=(1,1,0),no_disaster=(0,1,1)).items():
        u,R=design(mu,sc,W.Sm,use=use); k=scale(u,R,W.Sm,.1 if use!=(1,0,1) else .05); rows+=W.cmp(k[0]*C+k[1]*SH+k[2]*BD,tag,plan=plan,c=round(k[0],3),sh=round(k[1],3),bd=round(k[2],3),R=round(R,2)); show()
    # ideal partner: bell-shaped, no link, no disaster; reward needed
    G=np.random.default_rng(3).standard_normal((N,D),dtype=np.float32)*(.1/365**.5)
    for R in(.3,.4,.5):
        F=G+((R+.15*z[0])*.1/365).astype(np.float32)[:,None]; s=size(W.Sm,R,0.,ss=.1)*.52; rows+=W.cmp(s*F,f'ideal partner reward {R}',plan=plan,c=0,sh=0,bd=round(s,2),R=R); show()
    del G,F
    if plan==.14:
        W0=World(plan,joint=False); A0,s0,_=cats(W0.S,None,W0.S['f']); S0=eng(W0,fe,Rs,ss,z[1]); B0=eng(W0,fg,.20,gs,z[2]); u,R=design(mu,s0,W0.Sm); k=scale(u,R,W0.Sm,.1); rows+=W0.cmp(k[0]*(A0+lev(mu))+k[1]*S0+k[2]*B0,'D2 without the joint day',plan=plan,c=round(k[0],3),sh=round(k[1],3),bd=round(k[2],3),R=round(R,2)); show()
    del W
pd.DataFrame(rows).to_csv(HERE+'out_t4c.csv',index=False)
