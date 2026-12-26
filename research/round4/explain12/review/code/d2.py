import b3; from b3 import *
b3.IDIO=True
S_=lambda z,mn: SH(z[np.isfinite(z)]) if np.isfinite(z).sum()>=mn and np.nanstd(z)>1e-4 else np.nan
print('== same years: btc one book against coins'); 
for a in('2017-08-01','2018','2020','2021','2022'):
    m=cal>=T(a); s=np.array([S_(z,340) for z in Z2[:,m]]); long=np.isfinite(Z2[:,m]).mean(1)>.95; print(a,'btc %.2f all coins %.2f (n %d); coins alive the whole time %.2f (n %d)'%(s[0],np.nanmean(s[1:]),np.isfinite(s[1:]).sum(),np.nanmean(s[1:][long[1:]]),long[1:].sum()))
print('== own record or group: slope of later on earlier Sharpe across coins (2y+ before, 1y+ after)')
for c in('2020','2021','2022','2023','2024'):
    p=np.array([S_(z,600) for z in Z2[:,cal<T(c)]]); f=np.array([S_(z,300) for z in Z2[:,cal>=T(c)]]); k=np.isfinite(p)&np.isfinite(f); k[0]=False; x=p[k]-p[k].mean(); y=f[k]-f[k].mean(); b=(x@y)/(x@x); r=y-b*x; print(c,'n %d slope %.2f (%.2f) | btc before %.2f after %.2f; coins before %.2f after %.2f'%(k.sum(),b,(r@r/(len(x)-2)/(x@x))**.5,S_(Z2[0][cal<T(c)],1),S_(Z2[0][cal>=T(c)],1),p[k].mean(),f[k].mean()))
print('== what would each method have said, and what came')
def team(r,rs,C,ce): v0=ce**2+.25**2; w=v0/(v0+2*rs**2); return C+w*(r-.27-C)
E1=[]
for c in range(2016,2024):
    e=f'{c-1}-12-31'; m=cal<=T(e); q=fit(Z2,b=e,mind=340,quiet=True) if c>=2017 else None; b=Z2[0][m]; b=b[np.isfinite(b)]; b=b[-min(len(b),10*365):]; r=SH(b); co=[S_(z,340) for z in Z2[1:,m]]; Cc=np.nanmean(co) if np.isfinite(co).any() else np.nan; f=S_(Z2[0][~m],1); E1.append((c,r,Cc,team(r,1.15/(len(b)/365)**.5,Cc,.35),q['th'] if q else np.nan,f)); print(c,'own %.2f coins %.2f | team method %.2f | mine %.2f | came %.2f'%E1[-1][1:])
E1=np.array(E1)[1:]; print('mean miss: own %.2f team %.2f mine %.2f (windows overlap)'%tuple((E1[:,[1,3,4]]-E1[:,[5]]).mean(0)),'rms',np.sqrt(((E1[:,[1,3,4]]-E1[:,[5]])**2).mean(0)).round(2))
print('== other noise factors'); 
for i in(1.,1.3): b3.IDIO=False; fit(Z2,infl=i,name=f'inflation {i} 2010'); fit(Z2,infl=i,a='2015-10-01',shift=.1,name=f'inflation {i} 2015')
b3.IDIO=True; fit(Z2,a='2017-08-01',shift=.1,name='same years only, 8-2017+')
# future drift route
H=np.array([S_(z,700) for z in Hd]); R_=np.array([S_(z,700) for z in Z2]); k=np.isfinite(H)&np.isfinite(R_); k[0]=False; A_=np.c_[np.ones(k.sum()),H[k]]; w=np.sqrt(T1[k]); b=np.linalg.lstsq(A_*w[:,None],R_[k]*w,rcond=None)[0]; x=pd.Series(Z2[0],cal); h=pd.Series(Hd[0],cal); print('coins: rule S = %.2f + %.2f hold S'%tuple(b))
hb=SH(h['2015-10':].values); own=SH(x['2015-10':].dropna().values)-.1; print('btc hold S %.2f own rule S less .10 %.2f'%(hb,own))
for f in(.3,.5,.7,1.): print('future btc hold S',f,'coins line %.2f, half of btc residual kept %.2f'%(b[0]+b[1]*f,b[0]+b[1]*f+.5*(own-b[0]-b[1]*hb)))
