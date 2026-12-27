from two import *
g=100*(R1[0]-R1[1]*R1[2]); i=int(np.flatnonzero(RD=='2024-08-07')[0])
for j in range(i-6,i+1): print(str(RD[j])[:10],'book day %.2f%%'%g[j],'weight',round(R1[1][j],2),'losing',bool(R1[4][j,3]),'version 6 day %.2f%%'%(100*(R6[0]-R6[1]*R6[2])[j]))
A=soft.run(R1,**P1); r=[x.copy() for x in R1]; k=i-6+int(np.argmin(g[i-6:i+1])); r[0][k]=r[1][k]*r[2][k]; B=soft.run(r,**P1)
aft=slice(k+1,None); print('largest loss day',RD[k].date(),'| cut days after it',int(((A[1]<1)&(R1[1]>0))[aft].sum()),'without that one day',int(((B[1]<1)&(R1[1]>0))[aft].sum()),'| gain after it, points of the book in sum',round(100*A[0][aft].sum(),2),round(100*B[0][aft].sum(),2))
ge=g/100; on=R1[1]>0; import scipy.stats as st; print('tails of held days / own swing: Student fit',[round(x,2) for x in st.t.fit((ge[on]/R1[1][on]),floc=0)])
# effect of the largest single day of evidence on the belief, over the whole past
E=A[4]*100; 
for k in range(4): d=np.abs(np.diff(E[:,k])); o=np.sort(d)[::-1]; print(L.CONDS[k],'largest one-day moves of belief',np.round(o[:4],1),'on',[str(RD[m+1])[:10] for m in np.argsort(-d)[:2]])
