"""Where does F1 lose the great winners? before the move first reached one usual swing, or in pauses afterwards. python3 -B why_f1.py"""
from pg import *
def split(P_):
    A=np.zeros((2,2)); L=np.zeros(2)
    ep=[]
    for q in P_:
        v=eng.evol(q); s=np.zeros(len(q)); s[30:]=q[30:]/q[:-30]-1; m=roll(q,200); H=book2(q,s,v,v,m,.4,365.,True,True,False,tup({})); K=book2(q,s,v,v,m,.4,365.,True,True,False,tup(dict(F1=1.))); r=np.r_[q[1:]/q[:-1]-1,0]*50; z=s/(v*30**.5); d=np.diff(np.r_[0,(H>0).astype(int),0])
        for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
            if b<30 or a<200: continue
            f=np.flatnonzero(z[a:b]>=1); c=a+(f[0]+1 if len(f) else b-a); ep.append((H[a:b]@r[a:b],(H-K)[a:c]@r[a:c],(H-K)[c:b]@r[c:b],b-a,c-a))
    E=pd.DataFrame(ep,columns='profit before later days wait'.split()); t=E[E.profit>=E.profit.quantile(.9)]; l=E[E.profit<0]
    return dict(winner_profit=t.profit.sum(),lost_before=t.before.sum(),lost_later=t.later.sum(),wait_days=t.wait.median(),loser_loss=l.profit.sum(),saved_before=-l.before.sum(),saved_later=-l.later.sum())
S=pd.DataFrame({f:split([make(w,h)[0].p[::24][:-1] for w in WORLDS if FAM[w]==f for h in range(40)]) for f in dict.fromkeys(FAM.values())}); S['real, 4 books']=pd.Series(split([REAL.p[6*h::24] for h in range(4)])); print((S/S.loc['winner_profit']*100).round(1).drop('wait_days').to_string()); print(S.loc['wait_days'].to_string())
