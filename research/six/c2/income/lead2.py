# description of the unpassed design 2 on repaired data; 2011-16 is the choosing part
import fixed,pickle; from lib2 import *; from scipy.stats import norm
TT={m:tr2(fixed.load(m),'2025-03-20','hour',180) for m in US}; b=bk2(TT,'falls'); al=bk2(TT,'falls',1,True)
print('all years net Sharpe,t',np.round(st(b),2),' always long same hours 2017+',np.round(st(al['2017':]),2),'2011-16',np.round(st(al[:'2016']),2))
k=.04/(b.std()*252**.5); r=b*k; w=(1+r).cumprod(); print('scaled to 4 pc swing: worst fall %.1f worst day %.2f worst month %.2f'%(100*(1-w/w.cummax()).max(),100*r.min(),100*r.groupby(r.index.to_period('M')).sum().min()),str(r.idxmin())[:10])
for a,z in(('2018','2018'),('2020-02-20','2020-03-31'),('2020-03','2020-03'),('2022','2022')): print(a,z,round(100*r[a:z].sum(),2))
n=pd.Series(0.,r.index)
for m,T in TT.items(): n=n.add((p2(T,'falls')/T.sr*1e4*k/3).reindex(r.index).fillna(0),fill_value=0)
print('position, share of account: mean %.2f, q99 %.2f, max %.2f; nights held %.0f%%'%(n.mean()/1,n.quantile(.99),n.max(),100*(n>0).mean()))
h='/home/user/mint/research/bottle2/base_'; E=pd.DataFrame({a:pd.read_csv(h+a+'.csv',index_col=0,parse_dates=True).e1 for a in('btc','gold')}).loc['2015-10-01':].fillna(0); E['mint']=E.mean(axis=1); q=lambda x:x.groupby(x.index.to_period('M')).sum(); D=pd.DataFrame({**{c:q(E[c]) for c in E},'x':q(r)}).dropna()
print('monthly link btc %.2f gold %.2f mint %.2f (error %.2f)'%(*[D.x.corr(D[c]) for c in('btc','gold','mint')],len(D)**-.5)); L=D[D.mint<0]; print('MINT losing months',len(L),'mean %.3f (%.3f) all months %.3f'%(100*L.x.mean(),100*L.x.std()/len(L)**.5,100*D.x.mean()))
s=fixed.load('spxusd'); d=hd.at(s,days(),16,0).dropna(); d=np.log(d).diff(); z=pd.DataFrame(dict(x=r,s=d.shift(-1))).dropna()['2017':]; be=np.polyfit(z.s,z.x,1); e=z.x-be[0]*z.s; print('against S&P next day 2017+: beta %.3f link %.2f, rest Sharpe,t'%(be[0],z.x.corr(z.s)),np.round(st(e),2))
for c in(.5,1.,1.5,2.): print('cost',c,'2017+ net Sharpe,t',np.round(st(bk2(TT,'falls',c)['2017':]),2))
# formula of ../../years: chance = Phi(-growth/hypot(swing,doubt)), planned growth 10.1 - MINT .52, swing of years 16.5, excess reward from plan 15.4 at full size, T-bills 4
S,tb=.165,.04; g=.154+S*S/2-tb
dd=.058/1.0
def ch(a,x,sh): mu=tb+a*g+x*sh; v=(a*S)**2+x*x; G=mu-v/2; return G,norm.cdf(-G/np.hypot(v**.5,np.hypot(a*dd,x*.25)))
G0,c0=ch(.52,0,0); print('fused .52: growth %.3f chance %.3f'%(G0,c0)); H=st(b['2017':])[0]/2
for x in(.02,.04):
    lo,hi=.2,.6
    for _ in range(40): a=(lo+hi)/2; lo,hi=(a,hi) if ch(a,x,H)[0]<G0 else (lo,a)
    rng=np.random.default_rng(1); f=[]
    for aa,xx in((.52,0),(a,x)):
        rng=np.random.default_rng(1); Z=rng.standard_normal((4000,120,2)); dt=rng.standard_normal((4000,1,2)); R=(tb+aa*(g+dd*dt[...,0])+xx*(H+.25*dt[...,1]))/12+aa*S*Z[...,0]/12**.5+xx*Z[...,1]/12**.5; W=np.cumprod(1+R,1); f.append(100*np.median((1-W/np.maximum.accumulate(W,1)).max(1)))
    print('half reward %.2f swing %.2f: MINT %.3f chance %.3f, rough normal ten-year fall %.1f -> %.1f'%(H,x,a,ch(a,x,H)[1],*f))
