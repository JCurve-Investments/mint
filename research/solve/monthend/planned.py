from main import *
def net(lag=0):
    o=[]
    for c in('B10','B30'): x=X[c].dropna(); v=.10/vol(x); o.append(months((x*v).dropna(),lag,3)-.0004*v.groupby(v.index.to_period('M')).last())
    return pd.concat(o,axis=1).mean(axis=1)
n=net(); N1,e1=reward(n['1986':'2002-07']); N2,e2=reward(n['2015':'2025-06']); N3,e3=reward(n['2019-10':'2025-06']); e3b=max(e3,1/5.75**.5); e1b=max(e1,1/16.6**.5)
print('N1 %.2f (%.2f) N2 %.2f (%.2f) N3 %.2f (%.2f; 1/sqrt years %.2f)'%(N1,e1,N2,e2,N3,e3,1/5.75**.5))
bay=lambda x,e,m=0,s=.3:(x/e**2+m/s**2)/(1/e**2+1/s**2)
R1=.5*min(N1,N2,N3); R2=.74*bay(N1,e1b)
a=np.array([N1,.63,.37,.35,.03,-1.0]); y=np.array([16.6,24,13,16,18,7.]); e=1/np.sqrt(y); e[0]=e1b
# spread of areas by likelihood, flat start for the mean
G=np.linspace(0,1.2,241); ll=[]; M=[]
for t in G: w=1/(e**2+t**2); m=(w*a).sum()/w.sum(); M.append(m); ll.append(.5*np.log(w).sum()-.5*np.log(w.sum())-.5*(w*(a-m)**2).sum())
p=np.exp(np.array(ll)-max(ll)); p/=p.sum(); post=sum(pi*bay(N1,e1b,m,max(t,1e-6)) for pi,t,m in zip(p,G,M)); tau=(p*G).sum(); R3=.74*post
print('areas: spread %.2f, mean %.2f, US drawn to %.2f'%(tau,(p*np.array(M)).sum(),post)); print('R1 %.2f R2 %.2f R3 %.2f | kindest N3 %.2f, harshest %.2f'%(R1,R2,R3,N3,bay(N3,e3b)))
for s in(.2,.3,.5): print('   prior spread',s,'R2 %.2f'%(.74*bay(N1,e1b,0,s)))
d=n['1986':]; print('double cost N1 %.2f, N2 %.2f'%(reward(2*n-comb())['1986':] if 0 else reward((2*n-comb())['1986':'2002-07'])[0],reward((2*n-comb())['2015':])[0]))
t=yahoo('TLT'); 
for k in('TLT','IEF'):
    x=X[k].dropna(); m=months(x)-.0004; print(k,'net .02%%: mean %.2f%% a year, swing %.2f%%, reward %.2f (%.2f)'%((1200*m.mean(),100*m.std()*12**.5)+reward(m)),'since 2019-10 %.2f'%reward(m['2019-10':])[0],'worst windows',(100*m.nsmallest(4)).round(1).to_dict())
b=months(X.B30)*100; b2=months(X.A30.combine_first(X.A20))*100; print('worst 3-session windows 30y par bond, 1977 on',b2.nsmallest(5).round(1).to_dict()); r3=X.A30.combine_first(X.A20).rolling(3).sum()*100; print('worst any 3 sessions since 1977 %.1f, since 2002 %.1f'%(r3['1977':].min(),r3['2002':].min()),r3['1977':].nsmallest(6).round(1).to_dict())
