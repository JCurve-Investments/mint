"""1: overlap of the situations and of P1's cuts with version 6's protections, real path to June 2025; 2a: size of real lessons, both assets."""
from two import *
rng=np.random.default_rng(5); q=lambda x,k=2:round(float(x),k); on=R6[1]>0; hv=RF<=.75; ho=hv&on; c=R6[4]; base=ho.sum()/on.sum(); T=np.cumsum(on&~np.r_[False,on[:-1]])
def worth(r,X,ppy,B=1500,blk=90):
    """points a year of the book from half size on days X, after costs, at equal swing; block error"""
    g,w,f,u=r[:4]; ge=g-w*f; m=np.where(X,.5,1.); x=aw.follow(m,g,w,f,u); e=lambda i:100*ppy*((ge+x)[i].mean()/(ge+x)[i].std()-ge[i].mean()/ge[i].std())*ge[i].std(); k=len(g)//blk
    return e(slice(None)),np.std([e((rng.integers(0,k,k)[:,None]*blk+np.arange(blk)).ravel()) for _ in range(B)])
rows=[]
spell=lambda x:int((x&~np.r_[False,x[:-1]]).sum()); H_=lambda p:-sum(a*np.log2(a) for a in p if a>0)
for k,nm in enumerate(L.CONDS[:4]):
    x=c[:,k]&on; a,b_=x&hv,x&~hv; tab=np.array([[(a).sum(),(b_).sum()],[(ho&~x).sum(),(on&~hv&~x).sum()]])/on.sum(); mi=H_(tab.sum(1))+H_(tab.sum(0))-H_(tab.ravel())
    d=dict(lesson=nm,share=q(x.sum()/on.sum()),halved=q(a.sum()/x.sum()),phi=q(np.corrcoef(x[on],hv[on])[0,1]),told_by_protections=q(mi/H_(tab.sum(1))),days_left=int(b_.sum()),spells_left=spell(b_),trades_left=len(set(T[b_])),weight_in=q(R6[1][a].mean()),weight_out=q(R6[1][b_].mean()))
    for l,X in (('best',c[:,k]),('all',c[:,k]),('in',c[:,k]&hv),('out',c[:,k]&~hv)): v,e=worth(R1 if l=='best' else R6,X,365); d[l]=f'{v:+.1f} ({e:.1f})'
    rows.append(d)
D=pd.DataFrame(rows); print('held days',on.sum(),'halved',q(base),'trades',T[-1]); print(D.to_string()); D.to_csv(H2+'/out/overlap.csv',index=False)
s=soft.run(R1,**P1); cut=(s[1]<1)&on; print('P1 cut days',cut.sum(),'halved',q(hv[cut].mean(),3),'both halvings (factor<=.3)',q((RF[cut]<=.3).mean()),'trades',len(set(T[cut])),'held weight',q(R6[1][cut].mean(),3)); 
for k in range(4): z=cut&c[:,k]&(s[2][:,k]>0); print(L.CONDS[k],z.sum(),{int(y):int(z[RD.year==y].sum()) for y in set(RD.year[z])},'halved',q(hv[z].mean()) if z.any() else '')
# in which months the belief of each lesson was in use at all, and what the cut lesson would have hit on all its days
for k in range(4): z=(s[2][:,k]>0); print('in force',L.CONDS[k],z.sum(),'days',str(RD[z][0])[:7]+' to '+str(RD[z][-1])[:7] if z.any() else '','| highest belief points',q(100*s[4][:,k].max()))
# --- 2a spread of true lesson sizes: 8 estimates on own books (4 situations x 2 assets)
G=[z for z in jl0.reals()['gold'] if z['date']<='2025-06-30']; RG=jl0.arr(G); E=[]
for nm,r,p in (('btc6',R6,365),('btc1',R1,365),('gold',RG,252)):
    for k in range(4): v,e=worth(r,r[4][:,k],p); E.append((nm,L.CONDS[k],v,e)); 
E=pd.DataFrame(E,columns=['book','lesson','worth','err']); print(E.round(2).to_string())
for sel in (['btc6','gold'],['btc6'],['gold'],['btc1','gold']):
    z=E[E.book.isin(sel)]; Q=(z.worth**2/z.err**2).sum(); t2=np.arange(0,30,.05); ll=np.array([-.5*(np.log(z.err**2+t*t)+z.worth**2/(z.err**2+t*t)).sum() for t in t2]); up=t2[(ll.max()-ll)<1.35]; print(sel,'mean',q(z.worth.mean()),'chi2',q(Q),'of',len(z),'| spread of true sizes, most likely',q(t2[ll.argmax()]),'up to (95%)',q(up.max()),'| typical error',q((z.err**2).mean()**.5))
E.round(3).to_csv(H2+'/out/real_lessons.csv',index=False)
# past, all rules on version 6
r1,r6,h=R1,R6,RF; ge=r6[0]-r6[1]*r6[2]
