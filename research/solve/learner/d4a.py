"""what is knowing the cost worth? gain of the sign-free choice of clone over E1 when a side costs c (same in the whole record)"""
from d2c import *
R=pickle.load(open(W+'d2a.pkl','rb')); D=dev(); cost={m:M['cost'] for m,M in D.items()}
for f in 'BG':
    for kd in FAM:
        Z,ppy,names=arr(R,f,kd); base=np.array([cost[m] for m in names]); s=Z.sum(3); n=s[:,:,5]; sd=np.sqrt(s[:,:,1]/n-(s[:,:,0]/n)**2); wt=n[:,0]/ppy; out=[]
        turn=(s[:,I0,2]/n[:,I0]*ppy/ (base/1))  # in 1/target units
        for c in(.0002,.001,.003,.01,.03):
            k=(c/base)[:,None]; q=10*ppy[:,None]**.5; pay=.5/ppy[:,None]**.5*1.25*s[:,:,3]/n; free=(pay-k*s[:,:,2]/n)/sd*q; mon=(s[:,:,0]/n-k*s[:,:,2]/n)/sd*q; a=np.average(free,0,weights=wt); b=np.average(mon,0,weights=wt); j=int(a.argmax()); out.append((c,round(b[I0],2),C[j],round(b[j]-b[I0],2),round(a[j]-a[I0],2)))
        print(f,kd,out)
