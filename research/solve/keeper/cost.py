"""Step 1. Cost of holding fused MINT's Bitcoin half in funds. Run from /tmp: python3 /home/user/mint/research/solve/keeper/cost.py"""
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
from spec import *; import real,json
K='/home/user/mint/research/solve/keeper/'; T=pd.Timestamp; END=T('2025-07-01')
W=real.btc(); w,V=weights(W); w=w['E1']; D=pd.DatetimeIndex(W['days']); t6=D[0]+pd.to_timedelta(np.arange(len(w))*6,unit='h')
c=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']); c=c[c.open_time<END]; P=pd.Series(c.close.values,c.open_time+pd.Timedelta('1h')); P=P[~P.index.duplicated()]
H=pd.date_range('2015-09-01','2025-06-30 00:00',freq='h'); p=P.reindex(H).ffill().values   # price at each full hour
chk=pd.Series(W['p'][:-1],t6).reindex(H).dropna(); q=pd.Series(p,H).reindex(chk.index); print('price check: middle and worst gap against the engine',float((q/chk-1).abs().median()),float((q/chk-1).abs().max()))
p=pd.Series(p,H); p.update(chk); p=p.values                                                # the engine's own price where it has one
j=np.searchsorted(t6,H,'right')-1; js=np.searchsorted(t6,H,'left')-1; now,before,vol=w[j],w[js],V[js]
ir=np.repeat(pd.Series(W['ir'][:len(D)],D).reindex(H.normalize()[::24],method='ffill').values,24)[:len(H)]
@njit(cache=True)
def run(p,go,tar,v,ir,a,b,fee,edge):
    n=len(p); g=np.ones(n); h=0.; to=0.; no=0; hs=np.zeros(n); cst=np.zeros(n); O=np.zeros(n)
    for i in range(n-1):
        x=0.
        if go[i] and (abs(tar[i]-h)>edge or (tar[i]==0 and h!=0)): x=abs(tar[i]-h)*(a+b*v[i]); O[i]=abs(tar[i]-h); h=tar[i]
        r=p[i+1]/p[i]-1; o=-x+h*r+((1-h)*ir[i]-h*fee)/8760; cst[i]=x; hs[i]=h; g[i+1]=g[i]*(1+o); h=h*(1+r)/(1+o)
    hs[-1]=h; return g,hs,cst,O
def daily(go,tar,a=.0005,b=.02,fee=.0025,v=None):
    g,h,x,O=run(p,go,tar,vol if v is None else v,ir,a,b,fee,.02); s=pd.Series(g,H)[::24]; r=(s.shift(-1)/s-1).dropna(); k=pd.DataFrame(dict(h=h,x=x,o=O),H).resample('D'); return r['2015-10-01':],k.h.mean()['2015-10-01':],k.x.sum()['2015-10-01':],k.o.sum()['2015-10-01':]
b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); b=b[b.index<'2025-06-30']; g=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True)
six=(H.hour%6==0); r0,h0,x0,o0=daily(six,now,.0008,.02,0.,v=V[j]); print('my exchange ledger less e1: mean a year %.3f points, worst day %.5f, held %.3f/%.3f'%(100*365*(r0-b.e1.reindex(r0.index)).mean(),(r0-b.e1.reindex(r0.index)).abs().max(),h0.mean(),b.held.mean()))
ny=H.tz_localize('UTC').tz_convert('America/New_York'); nd=ny.tz_localize(None).normalize(); S=pd.DatetimeIndex(pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).index).normalize(); S=S[S<END]; ses=nd.isin(S)
half=np.zeros(len(H),bool); dd=pd.Series(nd)                                              # half days: day after Thanksgiving, 24 December, 3 July
thx=dd.dt.month.eq(11)&dd.dt.weekday.eq(4)&dd.dt.day.between(23,29); half=(thx|(dd.dt.month.eq(12)&dd.dt.day.eq(24))|(dd.dt.month.eq(7)&dd.dt.day.eq(3)&dd.dt.weekday.lt(4))).values
nyse=ses&np.where(half,ny.hour==13,ny.hour==16); print('sessions',nyse.sum(),'of',len(S[(S>=H[0])&(S<H[-1])]))
def blk(x,y=365):
    k=np.arange(len(x))//91; m=pd.Series(x).groupby(k).sum(); m=m[:-1] if len(x)%91 else m; return 100*y*np.mean(x),100*y/91*m.std()/len(m)**.5
def gap(r,base,tb):                                                                         # points on the whole account; raw, and at equal swing of the whole MINT
    gg=(g.e1-g.tb).reindex(r.index).fillna(0); A=.5*(base-tb)+.5*gg; B=.5*(r-tb)+.5*gg; raw=blk((B-A).values); k=A.std()/B.std(); return raw,blk((k*B-A).values),1/k
e=b.e1.reindex(r0.index); tb=b.tb.reindex(r0.index); R={}; out={}
def show(n,z):
    r,h,x,o=z; out[n]={}
    for a in('2015','2020','2022','2024'):
        raw,eq,k=gap(r[a:],e[a:],tb[a:]); out[n][a]=(raw,eq,k); print(f'{n:34s} {a} raw {raw[0]:+.2f} ({raw[1]:.2f}) equal swing {eq[0]:+.2f} ({eq[1]:.2f}) swing x{k:.3f} held {h[a:].mean():.3f} turnover {o[a:].mean()*365:.1f} cost {50*365*x[a:].mean():.2f} order days a year {365*(o[a:]>0).mean():.0f}')
    R[n]=r
show('exchange form (e1)',(r0,h0,x0,o0))
gross=daily(six,now,0,0,0,v=V[j]); show('exchange form, no costs',gross)
F=daily(nyse,before); show('FUND 16:00 New York sessions',F); Fg=daily(nyse,before,0,0,0); show('fund form, no costs',Fg)
show('16:00 New York all seven days',daily(ny.hour==16,before)); show('fund form, costs doubled',daily(nyse,before,.001,.04,.0025))
# the luck of the hour: timing part alone (no costs on either side)
Q=[]
for nm,wk in(('seven days',False),('sessions',True)):
    L=[]
    for h in range(24):
        z=daily((ny.hour==h)&(ses if wk else True),before,0,0,0)[0]; L.append(z)
    for a in('2015','2020','2022'):
        m=sum(L)/24; raw,eq,k=gap(m[a:],gross[0][a:],tb[a:]); hh=[gap(z[a:],gross[0][a:],tb[a:])[0][0] for z in L]; one=np.mean([gap(z[a:],gross[0][a:],tb[a:])[1][0] for z in L]); print(f'timing only, 24 hours, {nm:10s} {a} mean raw {raw[0]:+.2f} ({raw[1]:.2f}), at equal swing {one:+.2f}, hours from {min(hh):+.2f} to {max(hh):+.2f}, 16:00 {hh[16]:+.2f}'); Q.append((nm,a,raw,one))
print('past profit of the Bitcoin half above bills, points of account',{a:round(50*365*(e-tb)[a:].mean(),2) for a in('2015','2020','2022')})
pd.DataFrame(dict(e1=e,fund=F[0],held=F[1],tb=tb)).to_csv(K+'fund_daily.csv',float_format='%.8f'); pd.Series(nyse,H)[nyse].to_csv('/tmp/keeper_sessions.csv')
json.dump(dict(out={k:v for k,v in out.items()},Q=Q),open(K+'out_cost.json','w'),indent=0,default=float)
# real funds: closes against spot at the same moment, and the fund form on real closes
import os
def jy(s):
    j=json.load(open(f'/tmp/keeper_yh/{s}.json'))['chart']['result'][0]; i=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize(); return pd.Series(j['indicators']['quote'][0]['close'],i).dropna()
I=pd.read_csv('/tmp/keeper_yh/IBIT.csv',index_col=0,parse_dates=True).close; X=pd.DataFrame(dict(IBIT=I,FBTC=jy('FBTC'),BITB=jy('BITB'))); X=X[X.index<END]
sp=pd.Series(p,H)[nyse]; sp.index=nd[nyse]; X=X.join(sp.rename('spot')).dropna(); lr=np.log(X).diff().dropna(); d=lr.sub(lr.spot,axis=0); yrs=(X.index[-1]-X.index[0]).days/365.25
for k in('IBIT','FBTC','BITB'): print(k,X.index[0].date(),X.index[-1].date(),'drift against spot a year %.2f%%'%(100*d[k].sum()/yrs),'daily gap sd %.3f%%'%(100*d[k].std()),'end-to-end error of the drift %.2f'%(100*np.log(X[k]/X.spot).std()*2**.5/yrs),'largest %.2f%%'%(100*d[k].abs().max()))
# the same rule on real closes: value at closes, fund return against spot less fee, held part only
h=pd.Series(run(p,nyse,before,vol,ir,.0005,.02,.0025,.02)[1],H)[nyse]; h.index=nd[nyse]; h=h.reindex(X.index)
days=pd.Series(X.index,X.index).diff().dt.days
for n,f in(('IBIT',X.IBIT),('half IBIT half FBTC',None)):
    fr=f.pct_change() if f is not None else .5*X.IBIT.pct_change()+.5*X.FBTC.pct_change(); z=(.5*h.shift(1)*(fr-(X.spot.pct_change()-.0025*days/365))).dropna(); k=np.arange(len(z))//63; m=z.groupby(k).sum(); print('real fund less modelled fund,',n,'points of account a year %+.3f'%(100*z.sum()/yrs),'(%.3f)'%(100*m.std()*len(m)**.5/yrs))
