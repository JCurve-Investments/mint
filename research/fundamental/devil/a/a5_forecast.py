"""The forecast: rebuild its centre, change one ingredient at a time, then a different route (Bitcoin's own rise x exposure + shrunk timing)."""
from core_a import *
from scipy.stats import norm
H,g,T=prices(),gold(),bills(); B=pd.read_parquet('/tmp/work/devil_a/base.parquet')['2015-10-01':'2025-06-27']; Y=lambda x:36500*float(x.mean()); S=lambda x:float(x.mean()/x.std()*365**.5)
p=H[H.index.hour==0]; bx=p.pct_change().shift(-1).reindex(B.index).fillna(0)-T.reindex(B.index)/365; tr=B.xb-B.eb*T.reindex(B.index)/365; wb=float(B.eb['2020':].mean()); wg=float(B.eg['2020':].mean()); O={}
gx=g.pct_change().reindex(B.index).fillna(0)-T.reindex(B.index)/365; tg=B.g-T.reindex(B.index)/365+(1-B.eg)*.0025/365   # gold trend above bills, near enough
E={}
for a,z in(('2015-10','2019-12'),('2020-01','2022-12'),('2023-01','2025-06'),('2021-07','2025-06'),('2015-10','2025-06')):
    b,t=bx[a:z],tr[a:z]; e=float(B.eb[a:z].mean()); E[a+' to '+z]=dict(bitcoin_above_bills=round(Y(b),1),bitcoin_vol=round(100*b.std()*365**.5,1),bitcoin_sharpe=round(S(b),2),exposure=round(e,2),rule_above_bills_on_half=round(Y(t),1),timing_gain_on_half=round(Y(t)-e*Y(b),1),timing_se=round(boot(t-e*b)[1],1),rule_sharpe=round(S(t),2),half_vol=round(100*B.b[a:z].std()*365**.5,1),gold_rule_sharpe=round(S(tg[a:z]),2),mint_cagr=st(B.r,a,z)['cagr'])
O['eras']=E; [print(k,v) for k,v in E.items()]
tb=float(T.iloc[-1]); vb=float(B.b['2023-07':].std()*365**.5); vg=float(B.g['2023-07':].std()*365**.5); em=lambda N:(1-.5772)*norm.ppf(1-1/N)+.5772*norm.ppf(1-1/(N*np.e)); yb=len(B)/365
def centre(own=S(tr),early=2.12,ye=4.3,sdgrid=.158,N=50,other=.29,psd=.3466,vb=vb,mg=.3505,fund=.072,vol=None):
    a=(own*yb+early*ye)/(yb+ye)-sdgrid*em(N); s=(1/(yb+ye))**.5; m=(a/s**2+other/psd**2)/(1/s**2+1/psd**2); base=wb*tb+(.75-wb)*fund-.01; bg=tb-(1-wg)*.0025-wg*.004; mu=.5*(m*vb+base)+.5*(mg*vg+bg)-.002; sig=.5*np.hypot(vb,vg)*1.03
    need=(m*vb*100-.5*Y(tr-B.eb.mean()*bx))/wb; return dict(btc_half_sharpe=round(m,2),mean=round(100*mu,1),median_growth=round(100*(np.exp(mu-sig**2/2)-1),1),sharpe=round(mu/sig,2),bitcoin_rise_needed_above_bills=round(need,0))
O['team centre rebuilt']=centre()
O['one change at a time']={'without Bitcoin 2011-15':centre(ye=0.),'selection spread = sampling error (.27) not grid (.158)':centre(sdgrid=.27),'hand-set .2 removed from the pull width':centre(psd=(.3466**2-.04)**.5),'funding at last 6 months 4.4%':centre(fund=.044),'funding at Kraken-like level (.354 x 7.2%)':centre(fund=.0255),'other coins 0':centre(other=0.),'all first five':centre(ye=0.,sdgrid=.32,psd=(.3466**2-.04)**.5,fund=.0255),'upward: no selection cut':centre(N=2),'upward: half volatility of 2015-25':centre(vb=float(B.b.std()*365**.5))}
print(O['team centre rebuilt']); [print(k,v) for k,v in O['one change at a time'].items()]
# different route: Bitcoin's Sharpe as an asset (own record pulled to .4 +- .3), at recent volatility; timing gain scaled by volatility, pulled to the coins' figure
own=S(bx); se=(1/yb)**.5
def route(prior,psd,volb,shr,fund,gs=.35,n=4000,years=5,seed=5,out=False):
    m=(own/se**2+prior/psd**2)/(1/se**2+1/psd**2); sm=(1/(1/se**2+1/psd**2))**.5; q=volb/float(bx.std()*365**.5); tim=shr*Y(tr-B.eb.mean()*bx)*q/100; tse=boot(tr-B.eb.mean()*bx)[1]/100*shr*q
    R=np.random.default_rng(seed); xb=(B.b-B.b.mean()).values; xb=xb*vb/(xb.std()*365**.5); xg=(B.g-B.g.mean()).values; xg=xg*vg/(xg.std()*365**.5); res=[]; k=int(365*years)
    base=.5*(wb*tb+(.75-wb)*fund-.01+tb-(1-wg)*.0025-wg*.004)-.002; mu0=.5*(wb*m*volb+tim)+.5*gs*vg+base
    for _ in range(n):
        j=((R.integers(0,len(xb),k//91+1)[:,None]+np.arange(91))%len(xb)).ravel()[:k]; mu=.5*(wb*(m+sm*R.normal())*volb+tim+tse*R.normal())+.5*vg*(gs+.15*R.normal())+base; r=.5*xb[j]+.5*xg[j]+mu/365; e=np.cumprod(1+r); res.append((100*(e[-1]**(1/years)-1),r.mean()/r.std()*365**.5,100*(e/np.maximum(np.maximum.accumulate(e),1)-1).min(),(r.mean()-tb/365)/r.std()*365**.5))
    f=lambda i:[round(float(x),2) for x in np.percentile([z[i] for z in res],[5,25,50,75,95])]; return dict(bitcoin_above_bills=round(100*m*volb,1),timing_on_half=round(100*tim,1),mean=round(100*mu0,1),growth=f(0),sharpe=f(1),above_bills=f(3),fall=f(2),chance_25_7=round(float(np.mean([z[0]>=25.7 for z in res])),2))
vol=float(bx['2023-07':].std()*365**.5); O['my route']=dict(central=route(.4,.3,vol,.5,.044),low=route(.4,.15,vol,.25,.0255),high=route(.8,.3,.6,.75,.072),central_1y=route(.4,.3,vol,.5,.044,years=1)); print('recent Bitcoin vol',vol); [print(k,v) for k,v in O['my route'].items()]
put('forecast',O)
# the team's own simulation, same inputs, plain draw against circular draw
Q=pd.read_parquet(V+'parts.parquet')['2015-10-01':'2025-06-30']; xb=(Q.rb-Q.rb.mean()).values; xg=(Q.rg-Q.rg.mean()).values; xb=xb*.2777/(xb.std()*365**.5); xg=xg*.11705/(xg.std()*365**.5); res={}
def team(circ,mb,years=5,n=5000,mg=.3505):
    R=np.random.default_rng(4); k=int(365*years); o=[]; N=len(xb); bb=2*.016926; bg=2*.019554
    for _ in range(n):
        s=R.integers(0,N if circ else N-91,k//91+1); j=((s[:,None]+np.arange(91))%N).ravel()[:k]; v=np.exp(R.normal(0,.2)); r=.5*(v*xb[j]+((mb+.2114*R.normal())*.2777*v+bb)/365)+.5*(xg[j]+((mg+.1121*R.normal())*.11705+bg)/365)-.002/365; e=np.cumprod(1+r); o.append((100*(e[-1]**(1/years)-1),r.mean()/r.std()*365**.5,100*(e/np.maximum(np.maximum.accumulate(e),1)-1).min()))
    return [[round(float(x),1 if i!=1 else 2) for x in np.percentile([z[i] for z in o],[5,25,50,75,95])] for i in range(3)]
for c in(0,1): res['circular' if c else 'as the team draws']=dict(five_years=team(c,1.0207),one_year=team(c,1.0207,1)); print(c,res['circular' if c else 'as the team draws'])
res['circular, without Bitcoin 2011-15 (.84)']=dict(five_years=team(1,.84)); res['circular, all five changes (.58)']=dict(five_years=team(1,.58)); print(res['circular, without Bitcoin 2011-15 (.84)'],res['circular, all five changes (.58)']); put('forecast_simulation',res)
