"""CORE over the 24 order hours: improves on the unchanged version in both numbers? And the paper-test arithmetic"""
from own import *
M,I,X0=real(); END=RD<=pd.Timestamp('2025-06-26'); on=[(RD>='2015-10-01')&END,(RD>='2020-01-01')&END]; g={n:np.zeros((24,2)) for n in('A2','A4','F1','A3')}; B=np.zeros((24,2)); F=np.zeros((24,2)); f={n:np.zeros((24,2)) for n in g}
X={}
for i,sh in enumerate(range(-12,12)):
    for n in ['base']+list(g):
        r=core(M,I,n,shift=sh)[0]; X[n,i]=r
        for j,o in enumerate(on):
            if n=='base': B[i,j]=cagr(r[o]); F[i,j]=fall(r[o])
            else: g[n][i,j]=cagr(r[o])-B[i,j]; f[n][i,j]=fall(r[o])-F[i,j]
print('base over 24 hours: return since 2015 %.1f to %.1f, fall %.1f to %.1f'%(B[:,0].min(),B[:,0].max(),F[:,0].min(),F[:,0].max()))
for n in g: b=(g[n]>=-.25)&(f[n]<0); print(n,'keeps return within .25 AND smaller fall: since 2015',b[:,0].sum(),'since 2020',b[:,1].sum(),'both',b.all(1).sum(),'of 24 | mean change return',g[n].mean(0).round(2),'fall',f[n].mean(0).round(2),'| rank of the real hour in gain',[(g[n][:,j]>g[n][12,j]).sum()+1 for j in(0,1)])
c=M.ir; y={n:np.mean([X[n,i] for i in range(24)],0) for n in ['base']+list(g)}
for n in g:
    o=[]
    for on_ in on:
        u=(y[n]-c)[on_].std()/(y['base']-c)[on_].std(); d=(y[n]-(c+u*(y['base']-c)))[on_]; b=d[eng.cb(len(d),3000)].mean(1)*36500; o.append('%.2f (%.2f)'%(d.mean()*36500,b.std()))
    print(n,'average of 24 hours, advantage at equal swing',o)
for v,n in(('3','A2'),('3','A4'),('6','A2'),('6','A3')):
    a=one3(M,X0,v,{},{})[0]; b=one3(M,X0,v,CAND[n],{})[0]; o=on[0]; u=(b-c)[o].std()/(a-c)[o].std(); d=(b-(c+u*(a-c)))[o]; e=d[eng.cb(len(d),3000)].mean(1).std()*36500*(len(d)/365)**.5
    print(v,n,'error after one year %.1f points; years to see +.5 at two errors %.0f, +1.0 %.0f'%(e,(2*e/.5)**2,(2*e/1)**2)); 
    # chance that a rule without advantage passes the "confirmed" risk test on a two year window with a real fall
    z=d-d.mean(); r1=c[o]+u*(a-c)[o]; x1=r1+z; W=730; k=[(fall(x1[s:s+W]),fall(r1[s:s+W]),cagr(x1[s:s+W])-cagr(r1[s:s+W])) for s in range(0,len(z)-W,30)]; k=np.array(k); q=k[:,1]>=.5*fall(r1); print('     no-advantage copy passes "falls less than rival, return within one error" in',np.mean((k[q,0]<k[q,1])&(k[q,2]>-e/2**.5)).round(2),'of two-year windows with a fall of half size;',q.mean().round(2),'of windows have one')
