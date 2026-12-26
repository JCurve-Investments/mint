"""Part 4: original and refined candidates, one daily file; return and risk always from the same series."""
from base2 import *; import warnings; warnings.filterwarnings('ignore'); O={}; D=TB.index; G,Cp,Hh,_=FB.mixes(); R,X=Hh.R,Hh.X
# ---------- MINT
L0={'MINT original':account(M3,m1,start=None),'MINT refined (best)':K.ledger(M3,m1['wb'],m1['wg'],'best').total,'MINT refined, coins in own custody':K.ledger(M3,m1['wb'],m1['wg'],'best_outside').total,'MINT + 200-day original':account(M3,m2,start=None),'MINT + 200-day, refined costs':K.ledger(M3,m2['wb'],m2['wg'],'best').total}
# ---------- GROWTH: the record's own bets and its own gold (GLD, its .40% fee put back so that the fee can be charged by the ledger)
MG=real(.03); gl=X.gld(); gl=gl*np.exp(.004/365*(gl.index-gl.index[0]).days.values); MG.pg=gl.reindex(MG.days,method='ffill').values; MG.dec=MG.days.isin(gl.index); wbg=np.asarray(Hh.wb6_g); wgg=X.gold_hold().reindex(MG.days).fillna(0).values; assert len(wbg)==4*MG.n
gr=K.ledger(MG,wbg,wgg,'recorded'); gb=K.ledger(MG,wbg,wgg,'best'); chk=dly['GROWTH']; me=(.9*gr.total.reindex(D)+KC); O['check: my ledger against the GROWTH record, points a year and largest day']=[36500*float((me-chk).mean()),100*float((me-chk).abs().max())]
# ---------- CORE: funds at 16:00 New York; plain ledger with a reset zone
w,g=Hh.w_c_full,R.gold(); px=R.at(16); gdc=R.gd.reindex(R.CAL,method='ffill'); vb=R.ewv(px).fillna(.04).values; vg=R.ewv(R.gd).reindex(R.CAL,method='ffill').values
@njit(cache=True)
def core(w,g,rb,rg,idle,bill,cb,cg,sess,feeb,feeg,zone):
    n=len(w); E=1.; S=G_=0.; o=np.zeros((n,4))
    for i in range(n):
        E0=E; ib=.5*E-S; ig=.5*E-G_; ps=S*rb[i]; pg=G_*rg[i]; f=S*feeb/365+G_*feeg/365; S+=ps; G_+=pg; E+=ps+pg-f+ib*idle[i]+ig*max(bill[i]-.0025/365,0.)
        tS=.5*w[i]*E; tG=.5*g[i]*E; dS=dG=0.
        if i==0 or w[i]!=w[i-1] or (abs(S-tS)>zone*E): dS=tS-S
        if i==0 or g[i]!=g[i-1] or (abs(G_-tG)>zone*E): dG=tG-G_
        c1=abs(dS)*cb[i]; c2=abs(dG)*cg[i]; S+=dS; G_+=dG; E-=c1+c2; o[i]=E/E0-1,abs(dS)/E0,abs(dG)/E0,(c1+c2+f)/E0
    return o
rb,rg=px.pct_change().fillna(0).values,gdc.pct_change().fillna(0).values; idl=RES.reindex(R.CAL).fillna(0).values; bl=R.bill.values
def cr(side,vs,feeg,zone): return pd.DataFrame(core(w.values,g.values,rb,rg,idl,bl,.0005+.02*vb,side+vs*vg,np.zeros(1),.0025,feeg,zone),R.CAL,columns=['r','tb','tg','cost'])
c0,c1=cr(.0032,.02,0.,0.),cr(.0005,0.,-.003,.02); cd=(c1.r-c0.r).reindex(D)                 # GLD's .40% sits in its price; -.003 brings it to .10%
co=dly['CORE']; O['check: my ledger against the CORE record (.6 of it), points a year']=36500*float((.6*c0.r.reindex(D)+.2*RES+.1*CAT+KC-co).mean())
S={k:v.reindex(D) for k,v in L0.items()}; S['CORE original']=co; S['CORE refined']=co+.6*cd; S['CORE refined, no insurance fund']=S['CORE refined']-.1*xC
S['GROWTH original']=chk; S['GROWTH refined']=chk+.9*(gb.total-gr.total).reindex(D); S['GROWTH refined, full trend on the freed dollars']=S['GROWTH refined']+.1*(gb.total.reindex(D)-TB)
P=pd.DataFrame(S); P['T-bills']=TB; P.to_csv(OUT+'candidates_daily.csv',float_format='%.8f',index_label='date'); assert P.index.max()<END and P.notna().all().all()
# ---------- costs, turnover, money held (points and multiples of the account a year)
Y=len(D)/365
def mt(L,k,crash): z=L.reindex(D); return dict(costs=k*-36500*(z.btc_cost.abs()+z.gold_cost.abs()-z.fees).mean()*-1+(0.),turnover=k*float((z.btc_traded+z.pair_traded).sum())/Y,exchange_avg=100*(k*z.exchange.mean()+crash),exchange_max=100*(k*z.exchange.max()+crash))
def gold_t(wg,k,zone): return float(k*.5*np.abs(np.diff(wg)).sum()*365/len(wg))
led=lambda M,c,v:K.ledger(M,c['wb'],c['wg'],v); cg_=dict(wb=wbg,wg=wgg)
CT={'MINT original':mt(led(M3,m1,'recorded'),1,0),'MINT refined (best)':mt(led(M3,m1,'best'),1,0),'MINT refined, coins in own custody':mt(led(M3,m1,'best_outside'),1,0),'MINT + 200-day original':mt(led(M3,m2,'recorded'),1,0),'MINT + 200-day, refined costs':mt(led(M3,m2,'best'),1,0),'GROWTH original':mt(gr,.9,.1),'GROWTH refined':mt(gb,.9,.1),'GROWTH refined, full trend on the freed dollars':mt(gb,1.,.1)}
gt={}
for nm,(M,c,v,k) in {'MINT original':(M3,m1,'recorded',1),'MINT refined (best)':(M3,m1,'best',1),'MINT refined, coins in own custody':(M3,m1,'best_outside',1),'MINT + 200-day original':(M3,m2,'recorded',1),'MINT + 200-day, refined costs':(M3,m2,'best',1),'GROWTH original':(MG,cg_,'recorded',.9),'GROWTH refined':(MG,cg_,'best',.9),'GROWTH refined, full trend on the freed dollars':(MG,cg_,'best',1.)}.items():
    o=K.VARIANTS[v]; L=led(M,c,v).reindex(D); sgv=pd.Series(np.nan_to_num(gold_vol(M),nan=.01),M.days).reindex(D); rate_=o.get('gold_side',.0032)+o.get('gold_vol_slip',.02)*sgv; CT[nm]['turnover']+=k*float((L.gold_cost/rate_).sum())/Y
for nm,z in (('CORE original',c0),('CORE refined',c1),('CORE refined, no insurance fund',c1)): z=z.reindex(D); fee=36500*float((.5*pd.Series(g.values,R.CAL).reindex(D)).mean())*.004/365 if nm=='CORE original' else 2*.0; CT[nm]=dict(costs=.6*(36500*float(z.cost.mean())+(100*.004*.5*float(g.reindex(D).mean()))),turnover=.6*float((z.tb+z.tg).sum())/Y,exchange_avg=10.,exchange_max=10.)
# ---------- inside the day (functions of falls/code/c4_inside.py)
hh=FB.hourly(); y_=pd.read_parquet(f'{RAW}/tech1/yahoo.parquet',columns=['date','m','l','c']); y_=y_[y_.m=='GC=F']; y_.index=pd.to_datetime(y_.date.values); y_=y_[y_.index<END]; glw=(y_.l/y_.c.shift(1)-1).clip(upper=0,lower=-.12)
def inside(rs,w6,share,p6,goldw,a='2020-01-01'):
    Pp=hh.l[a:]; day0=M3.days[0]; k=((Pp.index-day0)//pd.Timedelta('6h')).values; gg=share*w6*(np.diff(p6)/p6[:-1])[:len(w6)]; cs=np.cumsum(gg.reshape(-1,4),1); pr=np.c_[np.zeros(len(cs)),cs[:,:3]].ravel(); i=k//4-(T(a)-day0).days; x=pr[k]+share*w6[k]*(Pp.values/p6[k]-1); d=pd.date_range(a,Z20); r=rs[a:].values; e=np.r_[1.,np.cumprod(1+r)]; pk=np.maximum.accumulate(e); low=pd.Series(x).groupby(i).min().reindex(range(len(r))).fillna(0).values; gz=share*goldw.reindex(d).values*glw.reindex(d).fillna(0).values; f=lambda q:100*float(max((1-e[1:]/pk[1:]).max(),(1-e[:-1]*(1+np.minimum(q,0))/pk[:-1]).max())); return f(low),f(low+gz)
cut=pd.DatetimeIndex(R.CAL+pd.Timedelta(hours=16)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); hp=w.shift(1).fillna(0)
def inside_core(rs):
    Pp=hh.l[A20:]; j=np.searchsorted(cut.values,Pp.index.values,side='right'); ok=j<len(cut); j=j[ok]; x=.3*hp.values[j]*(Pp.values[ok]/px.values[j-1]-1); off=(T(A20)-R.CAL[0]).days; k=j>=off; r=rs.values; e=np.r_[1.,np.cumprod(1+r)]; pk=np.maximum.accumulate(e); low=pd.Series(x[k]).groupby(j[k]-off).min().reindex(range(len(r))).fillna(0).values; gz=.3*Hh.wg_c.values*glw.reindex(D).fillna(0).values; f=lambda q:100*float(max((1-e[1:]/pk[1:]).max(),(1-e[:-1]*(1+np.minimum(q,0))/pk[:-1]).max())); return f(low),f(low+gz)
pg_=lambda c:pd.Series(np.r_[0,c['wg'][:-1]],M3.days); INS={}
for nm in S:
    if nm.startswith('CORE'): INS[nm]=inside_core(S[nm])
    elif nm.startswith('GROWTH'): INS[nm]=inside(S[nm],wbg,.5 if 'full' in nm else .45,M3.p6,pd.Series(np.r_[0,wgg[:-1]],MG.days))
    else: c=m2 if '200' in nm else m1; INS[nm]=inside(S[nm],np.asarray(c['wb']),.5,M3.p6,pg_(c))
# ---------- states, holding periods
b6=pd.Series(M3.p6,M3.t6)[lambda s:s.index<END]; pd0=b6[b6.index.hour==0]; pr=(pd0.shift(-1)/pd0-1).reindex(D).fillna(0); q=(1+pr).resample('QE').prod()-1; reg=pd.Series(np.where(q>.15,'bull',np.where(q<-.15,'bear','sideways')),q.index); rd=pd.Series(reg.reindex(D,method='bfill').values,D); O['quarters']=reg.value_counts().to_dict()
hold=pd.Series(np.asarray(m1['wb']).reshape(-1,4).mean(1),M3.days).reindex(D)>.001; pid=(hold!=hold.shift()).cumsum()
# ---------- planning: trend level drawn from N(14,4.6) at full size, arithmetic saving added, side incomes over their ranges
from sim import paths; _cb=cboot
J=np.concatenate([_cb(len(D),4000,seed=18),_cb(len(D),4000,seed=19)],1)[:,:3650]; gen=np.random.default_rng(8); LV,u1,u2,u3=gen.normal(14,4.6,4000),gen.uniform(0,1,4000)-.5,gen.uniform(0,1,4000)-.5,gen.uniform(0,6,4000)-3.; bill=TB.mean()*365
def plan(nm):
    k,cr_,ins={'M':(1.,0,0),'C':(.6,1,.1),'G':(.9,1,0)}[nm[0]]; k=1. if 'full' in nm else k; ins=0 if 'no insurance' in nm else ins; org={'M':'MINT + 200-day original' if '200' in nm else 'MINT original','C':'CORE original','G':'GROWTH original'}[nm[0]]
    side=(KC if cr_ else 0*KC)+(.2*RES if nm[0]=='C' else 0)+ins*CAT; own=(1-k-(.2 if nm[0]=='C' else 0)-ins-(.1 if cr_ else 0)); own=0 if nm[0] in 'CG' else own
    sav=36500*float((S[nm]-S[org]).mean()) if 'refined' in nm and 'full' not in nm and 'no insurance' not in nm else (36500*float((S['GROWTH refined']-S[org]).mean())/.9 if 'full' in nm else 36500*float((S['CORE refined']-S[org]).mean()) if 'no insurance' in nm else 0.)
    tr=S[nm]-side; ex=tr-k*TB if nm[0]!='M' else tr-TB
    if 'no insurance' in nm: ex=S[nm]-KC-.2*RES-.1*TB-.6*TB
    z=TB*(k+(own if nm[0]=='M' else 0) if nm[0]!='M' else 1.)+(ex-ex.mean())+side+(.1*TB if 'no insurance' in nm else 0); s2=(ex.std()*365**.5/k)**2; mu=k*(np.log1p(LV/100)+s2/2-bill)+sav/100+(u1*(1 if cr_ else 0)+u2*(.2 if nm[0]=='C' else 0)+u3*ins)/100
    q=paths(J,z.values,mu/365); a=lambda c,p:float(np.quantile(q[:,c],p)); return dict(saving_added=sav,ret=a(0,.5),low=a(0,.05),high=a(0,.95),fall5=a(1,.5),fall10=a(3,.5),bad10=a(3,.95),chance30=100*float((q[:,0]>=30).mean()),chance_loss=100*float((q[:,0]<0).mean()))
CAP={'MINT':'$10,000','GROWTH':'$20,000','CORE':'$2.5 million with class M of the insurance fund (minimum $250,000, extract), $250 million with SHRIX','CORE refined, no insurance fund':'$50,000'}
T_={}
for nm,x in S.items():
    m=metrics(x,TB); e=(1+x).cumprod(); L=np.log1p(x); per=L.groupby(pid.values).sum(); per=per[hold.groupby(pid.values).first().values]; top=per.sort_values()[-5:].sum()
    T_[nm]=dict(net=m['cagr'],gross=m['cagr']+CT[nm]['costs'],costs=CT[nm]['costs'],turnover=CT[nm]['turnover'],years={int(y):100*float((1+v).prod()-1) for y,v in x.groupby(x.index.year)},fall_close=m['maxdd'],fall_inside_coin=INS[nm][0],fall_inside_both=INS[nm][1],sharpe=m['sharpe_over_cash'],sortino=m['sortino'],swing=m['vol'],es5_day=m['es5_day'],es5_month=m['es5_month'],worst_month=m['worst_month'],longest_recovery=m['longest_underwater_days'],states={s:36500*float(x[rd==s].mean()) for s in('bull','sideways','bear')},best5=100*float(top/L.sum()),without_best5=100*float(np.expm1((L.sum()-top)*365/len(x))),since2022=metrics(x['2022':],TB['2022':])['cagr'],fall2022=metrics(x['2022':],TB['2022':])['maxdd'],exchange_avg=CT[nm]['exchange_avg'],exchange_max=CT[nm]['exchange_max'],smallest_account=CAP.get(nm,CAP[nm.split()[0]]),plan=plan(nm))
O['table']=T_
for o_,ns in {'MINT original':['MINT refined (best)','MINT refined, coins in own custody'],'MINT + 200-day original':['MINT + 200-day, refined costs'],'CORE original':['CORE refined','CORE refined, no insurance fund'],'GROWTH original':['GROWTH refined','GROWTH refined, full trend on the freed dollars']}.items():
    for n_ in ns: O.setdefault('refined against original',{})[n_]=versus(S[n_],S[o_])
lg={}
LL=dict(L0); LL['GROWTH original, trend only (.9, rest T-bills)']=.9*gr.total+.1*rf(M3,None); LL['GROWTH refined, trend only (.9, rest T-bills)']=.9*gb.total+.1*rf(M3,None)
for nm,x in LL.items(): z=metrics(x[START:],rf(M3)); lg[nm]={k:z[k] for k in('cagr','maxdd','sharpe_over_cash','sortino','es5_day','es5_month')}
O['since October 2015']=lg; pd.DataFrame({k:v[START:] for k,v in LL.items()}).to_csv(OUT+'candidates_long_daily.csv',float_format='%.8f',index_label='date')
save('p4',O); pd.set_option('display.width',250,'display.max_columns',20,'display.max_colwidth',40); print(clean({k:v for k,v in O.items() if k!='table'})); f=lambda v:' / '.join(f'{z:.1f}' if isinstance(z,(float,np.floating)) else str(z) for z in v.values()) if isinstance(v,dict) else (round(v,2) if isinstance(v,(float,np.floating)) else v)
for nm,v in T_.items(): print('##',nm); print('   ',{k:f(z) for k,z in v.items()})
