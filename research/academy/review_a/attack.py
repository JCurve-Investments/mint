from mysim import *
for t in('3%','real'):
    M=realM(t); on=(DAYS>='2020-01-01')&(DAYS<='2025-06-26'); f=M['ir'][on]; b=run(M)[0][on]
    a=pd.Series(M['fund']).rolling(30,min_periods=1).mean().shift(1).values; print(t,'share of days coins at .375 under OP',np.mean((a>M['ir']*365)[on]).round(3))
    for nm,o in {'6':{},'E1':dict(z=.5),'N2':dict(ma=False)}.items():
        n=len(M['fund']); wb,vb=coinbook(M['p'],o.get('ma',True),True,o.get('z',0.)); wg,pg,op=goldbook(M['gp'],M['gs'],True,n); w=np.r_[0,wb[:-1]]; E=ledger(M['p'],M['hi'],w,vb,wg,pg,op,M['ir'],M['fund'],M['kd'],np.full(n,.375),.1,1.,1.,False)[0]; r=(E[1:]/E[:-1]-1)[on]
        if nm=='6': b=r
        print('  all Bitcoin orders 6 h late',nm,round(cagr(r),2),round(fall(r),2),'equal',round(equal(r,b,f),2))
M=realM(); on=(DAYS>='2020-01-01')&(DAYS<='2025-06-26'); f=M['ir'][on]
for z in(.25,.5,.75,1.,1.5,2.):
    r=run(M,z=z)[0]; print('zone',z,[round(equal(r[m],run(M)[0][m],M['ir'][m]),2) for m in(on,(DAYS>='2015-10-01')&(DAYS<='2025-06-26'))])
r=run(M,kd=None)[0] if False else None
M2=dict(M); M2['kd']=M['ir'].copy(); M2['_c']={}; x=run(M2)[0][on]; y=run(M,ma=False,now=False,crash=0.)[0][on]; print('6 with crash money earning bills only',round(cagr(x),2),round(fall(x),2),'| version 2 against it, equal swing',round(equal(y,x,f),2))
q=M['p'][:-1]; 
for h in range(4):
    p=q[h::4]; v=vol(p); w=trend(p,zone(p,v,30,0.),rmean(p,200),v,.4,365.,True,True,.15,0); e=np.cumprod(1+np.r_[0,w[:-1]*(p[1:]/p[:-1]-1)]); d=1-e/np.maximum.accumulate(e); k=int(np.flatnonzero(DAYS=='2020-01-01')[0]); print('book',h,'loss on 1 Jan 2020',round(100*d[k],1),'share of days braked since 2020',round((d[k:]>.15).mean(),2))
