"""Topic 3: (a) what MINT's own orders cost at each account size, (b) twelve kinds of loss inside the falls."""
from com import *; import zipfile,glob
O={}; M=real(); m=mint(M); W=M.books.copy(); t6=M.t6[:-1]; dw=.125*np.abs(np.diff(W,axis=1,prepend=0.)); SZ=dw.sum(0)      # one book decides at each mark: order as a share of the account
P=account(M,m,parts=True,start=None)
def hourly_zip(d,mult):
    F=[]
    for f in sorted(glob.glob(f'/tmp/e8/raw/{d}/*.zip')):
        z=zipfile.ZipFile(f); x=pd.read_csv(z.open(z.namelist()[0]),header=None,low_memory=False); x=x[pd.to_numeric(x[0],errors='coerce').notna()].iloc[:,[0,1,2,3,4,7]].astype(float); F.append(x)
    x=pd.concat(F); x.columns=['t','o','h','l','c','q']; x['t']=np.where(x.t>1e14,x.t/1e6,x.t/1e3); x.index=pd.to_datetime(x.t,unit='s'); return cut(x[~x.index.duplicated()])
U=hourly_zip('um',1); S=hourly_zip('spot',1); print('perp hours',len(U),U.index[[0,-1]],'spot',len(S))
D=cut_=pd.read_parquet(RP+'depth.parquet'); D.index=pd.to_datetime(D.index*60,unit='s'); D=cut(D); K=cut(pd.read_parquet(RP+'kraken_book.parquet'))
mid=(K.spreads_bid_best_price+K.spreads_ask_best_price)/2; ks={k:((K[f'slippage_ask_slippage_{k}']/mid-1).clip(0)+(1-K[f'slippage_bid_slippage_{k}']/mid).clip(0))*5000 for k in('1k','10k','100k','1m')}; KS=pd.DataFrame(ks)     # one side, hundredths of a percent
wk=lambda i:(i.dayofweek>=5); O['kraken_cost_bp']={k:dict(typical=float(v.median()),weekend=float(v[wk(v.index)].median()),worst_1pct=float(v.quantile(.99)),worst=float(v.max()),aug5_2024=float(v['2024-08-05'].max())) for k,v in KS.items()}; print('Kraken, hundredths of a percent',clean(O['kraken_cost_bp']))
liq=lambda a:(K[f'liquidity_bid_liquidity_{a}']+K[f'liquidity_ask_liquidity_{a}'])/2; O['kraken_shape']=dict(share_of_1pct_within_005=float((liq('005')/liq('10')).median()),within_025=float((liq('025')/liq('10')).median())); print(O['kraken_shape'])
A=[1e4,1e5,1e6,1e7,1e8]; dep=np.stack([np.minimum(D[f'p-{k}'],D[f'p{k}']).values for k in range(1,6)],1); ok=np.isfinite(dep).all(1)&(dep[:,0]>0); dep=np.maximum.accumulate(dep[ok],1); DT=D.index[ok]; O['depth_1pct_musd']=dict(median=float(np.median(dep[:,0])/1e6),weekend=float(np.median(dep[wk(DT),0])/1e6),p1=float(np.quantile(dep[:,0],.01)/1e6),lowest=float(dep[:,0].min()/1e6),aug5=float(dep[DT.normalize()==pd.Timestamp('2024-08-05'),0].min()/1e6)); print('Binance money within 1%',O['depth_1pct_musd'])
def walk(q,dep,hs=.5):
    """average price paid beyond the middle, hundredths of a percent, for an order q taken at once; money spread evenly inside each band; past 5% the last band is repeated"""
    q=np.asarray(q,float)*np.ones(len(dep)); prev=np.zeros(len(dep)); c=np.zeros(len(dep)); left=q.copy()
    for k in range(5): band=np.maximum(dep[:,k]-prev,1.); t=np.minimum(left,band); c+=t*(k+.5*t/band)*100; left-=t; prev=dep[:,k]
    c+=left*(5+.5*left/np.maximum(dep[:,4]/5,1))*100; return hs+c/q
big=SZ[(SZ>0)&(t6>='2015-10-01')]; yr=((t6>='2015-10-01')).sum()/1460; O['orders']=dict(a_year=len(big)/yr,typical_share_of_account=float(np.median(big)),largest=float(big.max()),turnover=float(big.sum()/yr)); print('orders',O['orders'])
h=U.q.rolling(1).mean(); sig=(np.log(U.h/U.l)**2/(4*np.log(2))).rolling(24).mean()**.5; vol24=U.q.rolling(24).sum(); s24=sig*24**.5
VOL=[U.q.where(U.q>0).ffill()]
def sqrtlaw(q,ix,Y=1.,e=.5,hours=1):
    v=VOL[0].reindex(ix).values*hours; s=sig.reindex(ix).values*hours**.5; return Y*s*(q/v)**e*1e4
idx=U.index[U.index>='2023-01-01']; low=idx[(U.q[idx]<=U.q[idx].quantile(.01))]; wkn=idx[wk(idx)]; nor=idx[~wk(idx)]; aug=idx[idx.normalize()==pd.Timestamp('2024-08-05')]; rows=[]
for a in A:
    for nm,sh in(('typical order',np.median(big)),('largest order',big.max())):
        q=a*sh; w=walk(q,dep); g=lambda z:float(np.median(w[z])); r=dict(account=a,order=nm,order_usd=q,walk_normal=g(~wk(DT)),walk_weekend=g(wk(DT)),walk_worst1pct=float(np.quantile(w,.99)),walk_worst=float(w.max()),walk_aug5=float(w[DT.normalize()==pd.Timestamp('2024-08-05')].max()),law_normal=float(np.median(sqrtlaw(q,nor))),law_weekend=float(np.median(sqrtlaw(q,wkn))),law_thin_hours=float(np.median(sqrtlaw(q,low))),law_aug5=float(sqrtlaw(q,aug).max()),share_of_hour_volume=100*q/float(U.q[nor].median())); rows.append(r)
T=pd.DataFrame(rows); T.to_csv(OUT+'capacity_orders.csv',index=False,float_format='%.3f'); print('cost in hundredths of a percent of the order'); print(T.round(2).to_string())
# a year of MINT's own orders at the marks they really fall on
gl=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True); gl=cut(gl); gv=(gl.close*gl.volume).rolling(20).median(); gs=gl.adj.pct_change().rolling(60).std(); wg=pd.Series(m['wg'],M.days); og=.5*wg.diff().abs(); og=og[og>0]
def year(a,Y=1.,e=.5,hours=1,start='2020-01-01',end='2025-06-30'):
    z=(SZ>0)&(t6>=start)&(t6<=end); ix=t6[z]; n=(pd.Timestamp(end)-pd.Timestamp(start)).days/365.25; q=SZ[z]*a; c=np.nansum(SZ[z]*sqrtlaw(q,ix,Y,e,hours))/1e4*100/n
    # daily resets of the net Bitcoin size: small orders every midnight
    rs=.5*np.abs(P.wb*(P.rb-(.5*P.wb*P.rb+.5*P.wg*P.rg)))[start:end]; c2=np.nansum(rs.values*sqrtlaw(np.maximum(rs.values*a,1e-9),rs.index,Y,e,hours))/1e4*100/n
    G=og[start:end]; v=gv.reindex(G.index,method='ffill'); s=gs.reindex(G.index,method='ffill'); cg=float((G*Y*s*(G*a/v)**e).sum()*100/n); return dict(bitcoin=float(c),resets=float(c2),gold=cg,total=float(c+c2+cg))
Y_={}
for a in A+[3e8,1e9]:
    b=year(a); Y_[f'{a:g}']=dict(b,early_2017_2019=None,over_6_hours=year(a,hours=6)['total'],factor_half=year(a,Y=.5)['total'],factor_1_5=year(a,Y=1.5)['total'],exponent_06=year(a,e=.6)['total'],exponent_04=year(a,e=.4)['total'],walk_at_once=float(100*(np.interp(1,[0,1],[0,0])+sum(s*np.median(walk(a*s,dep))/1e4 for s in np.quantile(SZ[(SZ>0)&(t6>='2020')],np.linspace(.05,.95,10)))/10*((SZ>0)&(t6>='2020')).sum()/5.5)))
sv=np.nan_to_num(btc_vol(M),nan=.04); zz=(SZ>0)&(t6>='2020'); O['already_charged_beyond_fee_points_a_year']=float(100*(SZ[zz]*(.0003+.02*sv[zz])).sum()/5.5); print('the bench already charges, beyond the .05% fee, points a year',O['already_charged_beyond_fee_points_a_year'])
VOL[0]=S.q.where(S.q>0).ffill().reindex(U.index).ffill(); O['impact_if_all_in_binance_coin_market']={f'{a:g}':year(a)['total'] for a in A}; print('coin market only',O['impact_if_all_in_binance_coin_market']); VOL[0]=U.q.where(U.q>0).ffill()
O['impact_points_a_year']=Y_; print(pd.DataFrame(Y_).T.astype(float).round(3).to_string())
def cap(target,**k):
    lo,hi=4.,13.
    for _ in range(40): x=(lo+hi)/2; lo,hi=(x,hi) if year(10**x,**k)['total']<target else (lo,x)
    return 10**lo
O['capacity_musd']={f'{t} points a year':dict(middle=cap(t)/1e6,factor_1_5=cap(t,Y=1.5)/1e6,factor_half=cap(t,Y=.5)/1e6,exponent_06=cap(t,e=.6)/1e6,exponent_04=cap(t,e=.4)/1e6) for t in(.25,.5,1.)}; print(clean(O['capacity_musd']))
# ---- (b) inside the falls
import sys; sys.path.insert(0,'/home/user/mint/research/refine/falls/code'); sys.dont_write_bytecode=True
E=pd.read_csv('/home/user/mint/research/refine/falls/out/falls_table.csv'); E=E[(E.portfolio=='MINT')&(E.fall_pct>=4)]; hh=pd.concat([pd.read_csv(f'/tmp/ext/{f}',index_col=0,parse_dates=True).close.astype(float) for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]); c1=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True).close.astype(float); b1=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True).close.astype(float); hp=pd.concat([c1[c1.index<b1.index[0]],b1]); hp.index=hp.index.floor('h')+pd.Timedelta('1h'); hp=hp[~hp.index.duplicated()]; hp=hp[hp.index<=END].reindex(pd.date_range('2015-07-21',END,freq='h')).ffill(); hp=hp.where(hp>100).ffill()
hr=(hp/hp.shift(1)-1).fillna(0); wbh=pd.Series(m['wb'],t6).reindex(hr.index-pd.Timedelta('1h'),method='ffill'); wbh.index=hr.index; g=50*wbh.fillna(0)*hr; end_=g.index-pd.Timedelta('1h'); dow,hod=end_.dayofweek,end_.hour
wkend=((dow==4)&(hod>=21))|(dow==5)|((dow==6)&(hod<22)); night=~(((hod>=13)&(hod<21))&(dow<5))
gf=cut(pd.read_csv('/tmp/e8/raw/b1/GLD.csv',index_col=0,parse_dates=True)); gf.index=gf.index.normalize(); gf=gf[~gf.index.duplicated()].sort_index()
inn=pd.Series(False,M.days)
for _,e in E.iterrows(): inn[e.first_day:e.lowest_day]=True
inh=inn.reindex(end_.normalize()).fillna(False).values; ev=end_>=pd.Timestamp('2015-10-01'); yrs=ev.sum()/8766
cutt=lambda mask:dict(points_in_falls=float(g[mask&inh&ev].sum()),share_of_fall_loss=float(g[mask&inh&ev].sum()/g[inh&ev].sum()),share_of_hours=float((mask&inh&ev).sum()/(inh&ev).sum()),points_a_year_all=float(g[mask&ev].sum()/yrs),variance_share=float((g[mask&ev]**2).sum()/(g[ev]**2).sum()))
O['weekend']=cutt(wkend); O['outside US share hours']=cutt(night); print('weekend',clean(O['weekend'])); print('outside US hours',clean(O['outside US share hours']))
wkb=np.zeros(len(g)); 
# biggest single weekends
w_=pd.Series(np.where(wkend,g,0),end_)[ev]; O['worst_weekend']=float(w_.resample('W').sum().min()); 
gf=gf['2015-07-21':]; ses=gf.index; night_g=gf.open/gf.close.shift(1)-1; day_g=gf.close/gf.open-1; hold=pd.Series(m['wg'],M.days).shift(1).reindex(ses); ig=inn.reindex(ses).fillna(False).astype(bool); z=pd.Series(ses>=pd.Timestamp(START),ses); N_=50*hold*night_g; D_=50*hold*day_g; gap3=pd.Series(ses,ses).diff().dt.days>=3
O['gold']=dict(closed_hours_in_falls=float(N_[z&ig].sum()),open_hours_in_falls=float(D_[z&ig].sum()),worst_night=float(N_[z].min()),worst_weekend_or_holiday=float(N_[z&gap3].min()),closed_a_year=float(N_[z].sum()/yrs),open_a_year=float(D_[z].sum()/yrs),variance_share_closed=float((N_[z]**2).sum()/((N_[z]**2).sum()+(D_[z]**2).sum()))); print('gold fund',clean(O['gold']))
# delay: from the highest hourly price of each trade to the sale; and quicker or slower machinery
p6=M.p6[:-1]; giv=0.; giv_f=0.; n_=0
for q in range(4):
    w=W[q]; on=w>0; s=np.flatnonzero(on&~np.r_[False,on[:-1]]); e=np.flatnonzero(~on&np.r_[False,on[:-1]]); 
    for a,b in zip(s,np.r_[e,len(w)-1][:len(s)]):
        if t6[a]<pd.Timestamp(START): continue
        k=a+int(np.argmax(p6[a:b+1])); x=12.5*(w[k:b]*M.r6[k:b]); giv+=x.sum(); giv_f+=x[inn.reindex(t6[k:b].normalize()).fillna(False).values].sum(); n_+=1
O['delay_top_to_sale']=dict(points_a_year=float(giv/yrs),points_in_falls=float(giv_f),trades=n_); print('from the top of each trade to the sale',clean(O['delay_top_to_sale']))
base=account(M,m); FE=lambda x:float(sum((x-base)[e.first_day:e.lowest_day].sum() for _,e in E.iterrows())*100); O['delay_machine']={}
for nm,k in(('6 hours late',1),('24 hours late',4)): x=account(M,m,late=k); O['delay_machine'][nm]=dict(a_year=float(36500*(x-base).mean()),in_falls=FE(x),fall=100*float(mdd(x)))
sys.argv=['x']; import importlib.util; sp=importlib.util.spec_from_file_location('fb','/home/user/mint/research/refine/falls/code/base.py'); fb=importlib.util.module_from_spec(sp); sp.loader.exec_module(fb); p1=hp.reindex(pd.date_range('2015-07-21',END,freq='h')).values; Wh,_,_=fb.books(p1,ma=False,step=24); w24=Wh.mean(0); r1=np.diff(p1)/p1[:-1]; d24=pd.Series((.5*w24*r1).reshape(-1,24).sum(1),M.days); d4=pd.Series((.5*m['wb']*M.r6).reshape(-1,4).sum(1),M.days); O['delay_machine']['24 decision hours instead of 4 (before costs)']=dict(a_year=float(36500*(d24-d4)[START:].mean()),in_falls=float(100*sum((d24-d4)[e.first_day:e.lowest_day].sum() for _,e in E.iterrows()))); print(clean(O['delay_machine']))
Q=P[START:]; I=inn[START:]; O['parts_in_falls']={k:float(100*Q[k][I].sum()) for k in('total','btc','btc_cost','funding','gold','gold_cost','gold_cash','resets')}; O['parts_in_falls']['days']=int(I.sum()); print('parts in falls',clean(O['parts_in_falls']))
# both halves losing: points beyond what chance gives if gold's days are shifted against Bitcoin's
bo=(Q.btc<0)&(Q.gold<0); O['together']=dict(points_in_falls=float(100*(Q.gold[bo&I]).sum()),share_days=float(bo.mean()),shifted=float(np.mean([((Q.btc.values<0)&(np.roll(Q.gold.values,k)<0)).mean() for k in range(200,3000,50)]))); print('together',clean(O['together']))
# thin market inside the falls: impact at each account size on the orders that fell in the falls
IF=inn.reindex(t6.normalize()).fillna(False).values&(SZ>0)&(t6>='2020-01-01'); O['thin_in_falls_2020on']={f'{a:g}':float(np.nansum(SZ[IF]*sqrtlaw(SZ[IF]*a,t6[IF]))/1e2) for a in A}; O['turnover_in_falls']=float(SZ[IF].sum()); print('impact inside the falls since 2020, points in all',O['thin_in_falls_2020on'])
save('p3',O)
