from eng import *;import a1;from scipy.stats import norm
own=pd.read_csv('own.csv',index_col=0,parse_dates=True).reindex(a1.r.index);x5=pd.read_csv('own_exch.csv',index_col=0,parse_dates=True);k=a1.k;t=a1.t;cand=a1.f.cand;inc=a1.f.income
Y=5.5
def ex(s):return s-t
def setx(s,lvl):e=ex(s);return t+e-e.mean()+lvl/36500          # arithmetic excess points a year over bills
print('excess pts/yr 2020-25: reserve',36500*ex(own.reserve).mean(),'22+',36500*ex(own.reserve)['2022':].mean(),'shrix',36500*ex(own.shrix).mean(),'without 23-24',36500*ex(own.shrix)[~own.index.year.isin([2023,2024])].mean(),'crash',36500*k.mean(),'reg200',36500*ex(own.reg200).mean(),'mint',36500*ex(x5.mint).mean())
rng=np.random.default_rng(12);n=len(k);L=91;J=((rng.integers(0,n,(4000,n//L+1))[:,:,None]+np.arange(L)).reshape(4000,-1)[:,:n])%n
def gain(a,b):
    a,b=ex(a).values,ex(b).values;f=lambda A,B,ax=-1:(A.mean(ax)/A.std(ax)-B.mean(ax)/B.std(ax))*36500
    up=f(a,b)*b.std();z=f(a[J],b[J]);se=z.std();own_=f(a,b)*a.std()
    return f'at base swing {up:.2f} ({se*b.std():.2f}) p {1-norm.cdf(up/(se*b.std())):.3f} | at its own swing {own_:.2f} ({se*a.std():.2f}) | swing ratio {b.std()/a.std():.2f}'
def mk(reg,res,cat,cr,wr=.6,a=.2,b=.1):return wr*reg+a*res+b*cat+cr
M=x5.mint;R1r=.6*own.reg200+.4*own.reserve;R1x=.6*x5.mint200+.4*own.reserve
C=mk(own.reg200,own.reserve,own.shrix,k)
resL=setx(own.reserve,.68);catL=setx(own.shrix,2.5)
print('\nCORE full',stats(C,t),'\n ',gain(C,M));print('CORE - no crash, 10% bills',gain(C-k+.1*t,M))
A={'reserve at since-2022':mk(own.reg200,resL,own.shrix,k),'SHRIX at 2.5':mk(own.reg200,own.reserve,catL,k),'crash half':mk(own.reg200,own.reserve,own.shrix,.5*k),'all three':mk(own.reg200,resL,catL,.5*k),'all three, crash orders none':mk(own.reg200,resL,catL,0*k),'all three + crash .77 (half since-2022)':mk(own.reg200,resL,catL,k*(.77/(36500*k.mean())))}
for n_,s in A.items():print(n_,stats(s,t),'\n   vs MINT',gain(s,M))
# reg MINT without the 200-day rule and at average hour
wg=pd.read_csv('wg.csv',index_col=0,parse_dates=True).iloc[:,0];tr=pd.Series(1,SES).reindex(CAL).notna().values;idl=own.reserve.reindex(CAL).fillna(0)
def reg(ma,h):return account(book(at(h-1),at(h),tr,ma),wg,idl,at(h)).reindex(k.index)
hrs=[10,11,12,13,14,15,16];AV={ma:sum(reg(ma,h) for h in hrs)/7 for ma in(0,200)}
sh=lambda s:ex(s).mean()/ex(s).std()*365**.5
print('Sharpe by hour 200:',[round(sh(reg(200,h)),2) for h in hrs],'no rule',[round(sh(reg(0,h)),2) for h in hrs])
# level at mean single-hour Sharpe
def atS(s,S):e=ex(s);return t+e-e.mean()+S*e.std()/365**.5
ms=np.mean([sh(reg(0,h)) for h in hrs]);ms2=np.mean([sh(reg(200,h)) for h in hrs]);print('mean',ms,ms2)
Z=mk(atS(own.reg200,ms2),resL,catL,.5*k);print('knowable: + average hour',stats(Z,t),gain(Z,M));Z0=mk(atS(reg(0,16),ms),resL,catL,.5*k);print('knowable: no 200 rule, average hour',stats(Z0,t),gain(Z0,M))
r=lambda s:s['2022':];
def g22(a,b):
    a,b=ex(a)['2022':].values,ex(b)['2022':].values;m=len(a);JJ=((rng.integers(0,m,(4000,m//L+1))[:,:,None]+np.arange(L)).reshape(4000,-1)[:,:m])%m;f=lambda A,B:(A.mean(-1)/A.std(-1)-B.mean(-1)/B.std(-1))*b.std()*36500;return round(f(a,b),2),round(f(a[JJ],b[JJ]).std(),2)
print('since 2022 gain CORE vs MINT',g22(C,M),'all three',g22(A['all three'],M))
print('\nRound I regulated (own)',stats(R1r,t),'exchange MINT + fund reserve',stats(R1x,t),'exchange funding (first.csv)',stats(cand,t))
fr=pd.read_csv('/home/user/w/run/front/regulated_daily.csv',index_col=0,parse_dates=True)['60% MINT+200 + regulated'].reindex(k.index).fillna(0)
for n_,b in(('R1 stored',fr),('R1 regulated own',R1r),('R1 exch+fund reserve',R1x),('R1 exchange funding',cand)):print('CORE vs',n_,gain(C,b),'| haircut CORE',gain(A['all three'],b))
R1L=.6*own.reg200+.4*resL;print('like with like haircut: CORE vs R1 regulated',gain(A['all three'],R1L),'| crash orders none',gain(A['all three, crash orders none'],R1L));print('R1 + crash (54/36/10)',stats(.6*own.reg200+.3*own.reserve+k,t))
G=x5.growth;Gh=.9*x5.mint200+.5*k;print('GROWTH',gain(G,M),'since22',g22(G,M),'\n half crash',stats(Gh,t),gain(Gh,M),'22',g22(Gh,M))
# ---- planning
def plan(s,l=.14):return s-(np.log1p(s).mean()-np.log(1+l)/365)
def falls(s,q=(.5,.9)):
    w=np.cumprod(1+s.values[J],1);pk=np.maximum(np.maximum.accumulate(w,1),1);f=100*(1-w/pk).max(1);rr=100*(w[:,-1]**(365/n)-1);return 'blocks: fall mid %.1f, 1 in 10 %.1f; return mid %.1f, low tenth %.1f'%(np.median(f),np.quantile(f,.9),np.median(rr),np.quantile(rr,.1))
print('\nPAST blocks CORE',falls(C),'\nGROWTH',falls(G))
kc=k-k.mean()
for nm,cr in(('theirs: crash half',.5*36500*k.mean()),('half since-2022',.77),('conservative .5',.5),('none',0)):
    kk=kc*.5+cr/36500-.1*.01/365
    P1=mk(plan(own.reg200),setx(own.reserve,.34 if nm!='theirs: crash half' else .82),setx(own.shrix,2.5 if nm=='theirs: crash half' else 1.7),kk);P2=.9*(plan(x5.mint200)-.005/365)+kk
    print(nm,'CORE',stats(P1,t),falls(P1),'\n    GROWTH',stats(P2,t),falls(P2))
PM=plan(x5.mint)-.005/365;print('MINT60 planning',stats(.6*PM+.4*t,t),'R1',stats(.6*plan(own.reg200)+.4*setx(own.reserve,.34),t));
# ---- stresses
print('\nstress: exchange fails (dollars and coins there lost): CORE -10.0; GROWTH -(.45+.10)=-55 (gold half at a broker), pair included')
def shock(s,d,x):z=s.copy();z[T(d)]=(1+z[T(d)])*(1-x)-1;return stats(z,t)
print('CORE fail 9 Nov 2022',shock(C,'2022-11-09',.10),'5 Aug 2024',shock(C,'2024-08-05',.10));print('GROWTH fail 9 Nov 2022',shock(G,'2022-11-09',.55),'5 Aug 2024',shock(G,'2024-08-05',.55))
print('CORE SHRIX -19% on 5 Aug 2024',shock(C,'2024-08-05',.019),'-55%',shock(C,'2024-08-05',.055),'on Dec 2022',shock(C,'2022-12-01',.019));z=shock(C,'2024-08-05',.119);print('both',z)
S=pd.DataFrame(dict(core=C,core_knowable=A['all three'],growth=G,growth_half_crash=Gh,mint=M,round1_regulated=R1r));S.to_csv('/home/user/w/r/research/grand2/review/challenger/daily.csv',float_format='%.8f')
