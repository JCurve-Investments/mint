from mysim import *
rng=np.random.default_rng(5)
def rep(tag,start):
    M=realM(tag); on=(DAYS>=start)&(DAYS<='2025-06-26'); f=M['ir'][on]; n=on.sum(); ix=((rng.integers(0,n,(1500,n//91+1))[...,None]+np.arange(91))%n).reshape(1500,-1)[:,:n]
    V={'6':{},'5 old brake':dict(now=False),'2':dict(ma=False,now=False,crash=0.),'E1':dict(z=.5),'OP':dict(op=True),'coins .30':dict(S=.30),'N2':dict(ma=False),'6 no brake':dict(brake=9.),'6 no costs':dict(mult=0.),'E1 no costs':dict(z=.5,mult=0.),'2+E1':dict(ma=False,now=False,crash=0.,z=.5)}
    b=run(M)[0][on]; b0=run(M,mult=0.)[0][on]; b2=run(M,**V['2'])[0][on]; print(f'--- funding {tag} from {start}: mean funding {M["fund"][on].mean():.3f}, bills {f.mean()*365:.3f}')
    for k,o in V.items():
        r,c,cl,t=run(M,**o); r=r[on]; y=b0 if k=='E1 no costs' else b2 if k=='2+E1' else b; print(f'{k:12s} ret {cagr(r):6.2f} fall {fall(r):6.2f} swing {100*(r-f).std()*365**.5:5.2f} | equal {equal(r,y,f):+.2f} ({equal(r[ix],y[ix],f[ix]).std():.2f}) cost {100*c[1:][on].mean()*365:.2f} closed {cl}')
    if start>'2016':
        r=run(M,start=int(np.flatnonzero(on)[0]))[0][on]; print(f'6 fresh brake/book at start: {cagr(r):.2f} {fall(r):.2f}')
if __name__=='__main__':
    for t in('3%','real'):
        for s in('2020-01-01','2015-10-01'): rep(t,s)
    M=realM(); on=DAYS>='2020-01-01'; print('kd a year %',100*M['kd'][on].mean()*365,'res-bills %',100*(M['res'].values[on]-M['ir'][on]).mean()*365, 'reserve days before 2020',M['res'][~on].notna().sum(),'bills 2015-19',100*M['ir'][~on].mean()*365)
