"""Errors when histories are the unit: every training world of history (g,h) sits on the same raw draw, so worlds are averaged first, then compared across (g,h)."""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/mint/research/academy')
import run; from run import *; import worlds
n=int(sys.argv[1]); p,k=int(sys.argv[2]),int(sys.argv[3]); J=['6','N2','T1','E1','OP','GC']; rows=[]
for w in worlds.ALL[p::k]:
    for g in(1,2):
        R=np.empty((n,len(J),N3)); F=np.empty((n,N3)); b=0
        for h in range(n):
            M,x=worlds.make(w,g,h,8001); c={}; F[h]=M.ir[S0:]
            for j,m in enumerate(J): R[h,j]=one(M,x,*FROZEN[m],c)[0][S0:]
        B=R[:,0]
        for j,m in enumerate(J[1:],1): s=(B-F).std()/(R[:,j]-F).std(); d=cagr(scaled(R[:,j],F,s))-cagr(B); rows+=[(worlds.FAM[w],w,g,h,m,d[h]) for h in range(n)]
pd.DataFrame(rows,columns='family world g h name eq'.split()).to_csv(f'/tmp/ac_review_b/cl{p}.csv',index=False)
