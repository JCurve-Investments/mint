"""B5: year to year, stress table, company limits, longer history."""
from designs import *; import json
a='2020'; t=BL[a:]; O={}; w1=shrunk(risk=.082); B=build(w1); D5=B['D5 joint']
R0w=reg_w(ma=0); R0f=reg_acct(R0w,RG,BL); R1b=reg_acct(Rw1,RG,BL)
corr=.6*reg_acct(Rw1,RG,RES_)+.2*shift(RES_,BL,.7)+.1*shift(CAT_,BL,2.5)+.5*OLD.reindex(R.CAL); gcorr=.9*M2+.5*OLD
BOOK={'MINT':M0,'MINT + 200-day':M2,'60% MINT + T-bills':.6*M0+.4*TB,'CORE':CORE,'GROWTH':GROWTH,'D5 (SPREAD)':D5,'D1':B['D1 shrunk weights'],'D2':B['D2 control rule'],'D3':B['D3 spread trend'],'D4':B['D4 shared money'],'CORE as reviewed in Round II':corr,'GROWTH as reviewed in Round II':gcorr}
BOOK={k:v.reindex(D20) for k,v in BOOK.items()}
px=btc()[::4].reindex(DAYS); pr=px.shift(-1)/px-1; q=(1+pr[a:]).resample('QE').prod()-1; reg=pd.Series(np.where(q>.15,'bull',np.where(q<-.15,'bear','sideways')),q.index); O['quarters']=reg.value_counts().to_dict(); rd=pd.Series(reg.reindex(D20,method='bfill').values,D20)
hold=pd.Series(W1.mean(0).reshape(len(DAYS),4).mean(1),DAYS)[a:]>.001; pid=(hold!=hold.shift()).cumsum()
J=rng_ix(len(D20),4000,91,21)
costs=dict(zip(BOOK,[None]*len(BOOK)))
def cst(m): p=mint(*m,parts=True)[a:]; return float(-(p.b_cost+p.b_drift+p.g_cost+p.g_drift+p.split).mean()*36500+100*.5*RG[a:].mean()*.004+.5)     # trading, gold fund fee, upkeep of the pair
c0,c2,c4=cst((btc_hold(),WG)),cst((W1,WG)),cst((W4,WG)); rc=lambda w:float((reg_acct(w,RG,mult=1.)-reg_acct(w,RG,mult=2.))[a:].mean()*36500+.5*w[a:].mean()*.25+.5*RG[a:].mean()*.4+.12)
r1,r4=rc(Rw1),rc(Rw4); kk=.5                                                # crash orders: fees already inside, spread out over the fills
CO={'MINT':c0,'MINT + 200-day':c2,'60% MINT + T-bills':.6*c0,'CORE':.6*r1+.2*.9+.1*1.8,'GROWTH':.9*c2,'D5 (SPREAD)':.5*c4+.5*r4,'D1':w1['ex']*c4+w1['reg']*r4+w1['cat']*1.8,'D2':.9*c2+.1,'D3':.45*(c4+r4),'D4':c2}
for n,x in BOOK.items():
    e=(1+x).cumprod(); y=x-t; m=(1+x).resample('ME').prod()-1; ro=e.pct_change(365).dropna(); ro2=pd.concat([pd.Series([1.],[D20[0]-pd.Timedelta('1D')]),e]).pct_change(365).dropna(); dd=1-e/np.maximum(e.cummax(),1); pk=np.maximum(e.cummax(),1); under=(e<pk*(1-1e-12)); g=(~under).cumsum(); longest=int(under.groupby(g).sum().max())
    L=np.log1p(x); per=L.groupby(pid.reindex(D20).values).sum(); per=per[hold.groupby(pid).first().values]; gp=np.log1p(x-t).groupby(pid.reindex(D20).values).sum(); s=stats(x); bt=cagr(x.values[J])
    O[n]=dict(ret=s['ret'],fall=s['fall'],swing=s['swing'],sharpe=s['sharpe'],since2022=stats(x['2022':])['ret'],ret_90_range=[np.quantile(bt,.05),np.quantile(bt,.95)],
      years={str(k):100*((1+v).prod()-1) for k,v in x.groupby(x.index.year)},rolling_year_above_0=float((ro2>0).mean()),rolling_year_above_30=float((ro2>.3).mean()),months_up=float((m>0).mean()),
      best5_periods_share_of_profit=float(per.sort_values()[-5:].sum()/L.sum()),return_without_best5=100*(np.exp((L.sum()-per.sort_values()[-5:].sum())*365/len(x))-1),bitcoin_periods=int(len(per)),
      longest_recovery_days=longest,regime={k:36500*float(x[rd==k].mean()) for k in('bull','sideways','bear')},sortino=float(y.mean()*365/(np.minimum(y,0)**2).mean()**.5/365**.5),calmar=s['ret']/s['fall'],
      worst_day=100*x.min(),worst_month=100*m.min(),tail_1pct_average=100*float(x.sort_values()[:20].mean()),yearly_costs=CO.get(n))
CAP={'MINT':'$10,000','MINT + 200-day':'$10,000','60% MINT + T-bills':'$10,000','CORE':'$50,000 (fund reserve); SHRIX class I lists a $25 million minimum','GROWTH':'$20,000 (crash orders too small below)','D5 (SPREAD)':'$50,000 (reserve and four speeds; $20,000 without the reserve)'}
for k,v in CAP.items(): O[k]['capital_needed']=v
# ---------- who earns when the trend engine loses
mo=lambda x:x.reindex(D20).add(1).resample('ME').prod()-1; mt=mo(M2)-mo(TB); bad=mt<0; P=mint(W1,WG,parts=True)
C_={'crash orders as recorded':KC_,'crash orders cautious':K,'fund reserve as recorded':RES_-BL,'fund reserve cautious':RES-BL,'SHRIX as recorded':CAT_-BL,'SHRIX cautious':CAT-BL,'gold half (on the account)':P.filter(like='g_').sum(axis=1)-.5*TB,'hedged pair (on the account)':P.b_pair}
O['months the trend loses']=dict(months=int(bad.sum()),of=len(bad),average_loss_pct=100*float(mt[bad].mean()))
for k,v in C_.items():
    z=100*mo(v); bb=z[bad]; O['months the trend loses'][k]=dict(pct_a_month_when_losing=float(bb.mean()),se=float(bb.std()/len(bb)**.5),pct_a_month_when_winning=float(z[~bad].mean()),share_positive=float((bb>0).mean()))
full=mo(M2-.5*0); bt_=mo(P.filter(like='b_').sum(axis=1)-.5*TB); bad2=bt_<0; z=100*mo(P.filter(like='g_').sum(axis=1)-.5*TB); O['gold half when the Bitcoin half loses']=dict(months=int(bad2.sum()),bitcoin=100*float(bt_[bad2].mean()),gold=float(z[bad2].mean()),se=float(z[bad2].std()/bad2.sum()**.5),gold_other_months=float(z[~bad2].mean()))
# ---------- company limits. shares: coins and dollars on an exchange; coins in funds by custodian; gold by vault
rk=lambda q:q
def lim(name,x,mx,note,extra=0.):
    x=(x-extra/36500).reindex(D20); s=stats(x); big=max(mx,key=mx.get); l=mx[big]; f=lambda rec:round(100*l*(1-rec),1); e=x.copy(); d=T('2024-08-05'); e[d]-=l; 
    return dict(ret=s['ret'],fall=s['fall'],sharpe=s['sharpe'],since2022=stats(x['2022':])['ret'],shares_at_peak={k:round(100*v,1) for k,v in mx.items()},largest=big,loss_0_back=f(0),loss_50_back=f(.5),fall_if_it_fails_in_a_bad_week=stats(e)['fall'],extra_cost=extra,note=note)
C='custodian Coinbase (IBIT)'; X_='exchange'; J_='vault JPMorgan (GLDM, IAU)'
half=K/2
LIM={}
LIM['MINT']={'as designed':lim('',M0,{X_:.5,J_:.425},'one exchange, one gold fund'),
 '25%':lim('',R0f,{C:.2125,'custodian Fidelity (FBTC)':.2125,J_:.2125,'vault Royal Canadian Mint (PHYS)':.2125},'funds only, two Bitcoin and two gold funds, bills direct',.03),
 '10%':lim('',.94*R0f+.06*BL,{C:.10,'custodian Fidelity (FBTC)':.10,'custodian Gemini (HODL)':.10,'custodian BitGo (DEFI)':.05,'futures fund (BITO)':.05,J_:.10,'vault Royal Canadian Mint (PHYS)':.10,'vault ICBC Standard (BAR)':.10,'vault HSBC (GLD)':.10},'five Bitcoin and four gold funds; size 94%',.20),
 '5%':lim('',.47*R0f+.53*BL,{C:.05,'custodian Fidelity (FBTC)':.05,'custodian Gemini (HODL)':.05,'custodian BitGo (DEFI)':.025,'futures fund (BITO)':.025,J_:.05,'vault Royal Canadian Mint (PHYS)':.05,'vault ICBC Standard (BAR)':.05,'vault HSBC (GLD)':.05},'size 47%, rest in bills',.12)}
LIM['GROWTH']={'as designed':lim('',GROWTH,{X_:.55,J_:.3825},'one exchange'),
 '25%':lim('',.30*M2+.60*R1b+K,{X_:.25,C:.13,'custodian Fidelity (FBTC)':.125,J_:.2,'vault Royal Canadian Mint (PHYS)':.1825},'a third of the trend and the crash dollars on the exchange',.03),
 '10%':lim('',.90*R1b+K,{X_:.10,C:.10,'custodian Fidelity (FBTC)':.10,'custodian Gemini (HODL)':.10,'custodian BitGo (DEFI)':.04,'futures fund (BITO)':.0425,J_:.10,'vault Royal Canadian Mint (PHYS)':.10,'vault ICBC Standard (BAR)':.09,'vault HSBC (GLD)':.0925},'only crash dollars on the exchange',.18),
 '5%':lim('',.47*R1b+.48*BL+half,{X_:.05,C:.05,'custodian Fidelity (FBTC)':.05,'custodian Gemini (HODL)':.05,'custodian BitGo (DEFI)':.025,'futures fund (BITO)':.025,J_:.05,'vault Royal Canadian Mint (PHYS)':.05,'vault ICBC Standard (BAR)':.05,'vault HSBC (GLD)':.05},'trend 47%, half the crash dollars',.12)}
LIM['CORE']={'as designed':lim('',CORE,{C:.3775,J_:.255,X_:.10,'short fund (BITI)':.25,'SHRIX':.10},'one Bitcoin fund; the short leg can reach 25% when the trend is out'),
 '25%':lim('',CORE,{C:.19,'custodian Fidelity (FBTC)':.1875,J_:.13,'vault Royal Canadian Mint (PHYS)':.125,X_:.10,'short fund (BITI)':.25,'SHRIX':.10},'two Bitcoin and two gold funds',.03),
 '10%':lim('',.6*R1b+.2*RES+.1*CAT+K,{C:.10,'custodian Fidelity (FBTC)':.10,'custodian Gemini (HODL)':.10,'custodian BitGo (DEFI)':.055,J_:.10,'vault Royal Canadian Mint (PHYS)':.08,'vault ICBC Standard (BAR)':.075,X_:.10,'short fund (BITI)':.10,'SHRIX':.10},'idle trend money in bills, not in the reserve',.12),
 '5%':lim('',.47*R1b+.10*RES+.05*CAT+.33*BL+half,{C:.05,'custodian Fidelity (FBTC)':.05,'custodian Gemini (HODL)':.05,'custodian BitGo (DEFI)':.05,'futures fund (BITO)':.05,J_:.05,'vault Royal Canadian Mint (PHYS)':.05,'vault ICBC Standard (BAR)':.05,'vault HSBC (GLD)':.05,X_:.05,'short fund (BITI)':.05,'SHRIX':.05},'half of everything',.12)}
LIM['D5 (SPREAD)']={'as designed':lim('',D5,{X_:.25,C:.2313,J_:.425,'short fund (BITI)':.125},'one fund each'),
 '25%':lim('',D5,{X_:.25,C:.1157,'custodian Fidelity (FBTC)':.1156,J_:.2125,'vault Royal Canadian Mint (PHYS)':.2125,'short fund (BITI)':.125},'two Bitcoin and two gold funds',.03)}
O['company limits']=LIM
# ---------- longer history, trend parts only (exchange form, no crash orders, no reserve)
LH={}
for n,x in {'MINT':M0,'MINT + 200-day':M2,'four speeds + 200-day':M4}.items():
    LH[n]={p:stats(x[u:v],TB) for p,(u,v) in {'Oct 2015-2019':('2015-10','2019'),'Oct 2015-Jun 2025':('2015-10','2025')}.items()}
LH['four speeds against MINT + 200-day, Oct 2015 on']=versus(M4['2015-10':],M2['2015-10':],falls=False)
# gold alone from 2006: rule of MINT (50/200) and spread rule (four pairs), daily closes, .4% round cost each side .32
gd=gld(); r_=gd.pct_change(); v=pd.Series(ew(r_.values),gd.index)*252**.5; tq=pd.read_csv(X.R+'t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tq=pd.to_numeric(tq,errors='coerce').ffill().reindex(gd.index,method='ffill')/25200
def gb(pairs):
    w=sum((gd.rolling(f).mean()>gd.rolling(s_).mean()).astype(float) for f,s_ in pairs)/len(pairs)*np.minimum(1,.12/v); w=w.clip(upper=.85); h=[0.]
    for z in w.fillna(0): h.append(z if abs(z-h[-1])>.2 or (z==0 and h[-1]>0) else h[-1])
    h=pd.Series(h[1:],gd.index).shift(1).fillna(0); return (h.shift(1).fillna(0)*r_-(h-h.shift(1).fillna(0)).abs()*.0035+(1-h.shift(1).fillna(0))*tq).fillna(0),h
def ls(x,u,v_): x=x[u:v_]; e=(1+x).cumprod(); d=x-tq.reindex(x.index); return dict(ret=100*(e.iloc[-1]**(252/len(x))-1),fall=100*float((1-e/e.cummax()).max()),sharpe=float(d.mean()/d.std()*252**.5))
for n,pp in {'gold 50/200':[(50,200)],'gold, four pairs':[(10,40),(25,100),(50,200),(100,300)]}.items():
    x,h=gb(pp); LH[n]={p:ls(x,u,v_) for p,(u,v_) in {'2006-2015':('2006','2015'),'2016-Jun 2025':('2016','2025'),'2006-Jun 2025':('2006','2025')}.items()}
    if n=='gold 50/200': c=h['2006':].mean(); LH['gold held always at the same average size']={p:ls(c*r_+(1-c)*tq,u,v_) for p,(u,v_) in {'2006-2015':('2006','2015'),'2016-Jun 2025':('2016','2025'),'2006-Jun 2025':('2006','2025')}.items()}
O['longer history']=LH
f=lambda x:json.loads(json.dumps(x,default=float),parse_float=lambda v:round(float(v),2)); json.dump(f(O),open('../out/stress.json','w'),indent=1)
Z=pd.DataFrame(BOOK); Z['T-bills']=TB; Z['crash orders cautious']=K; Z['fund reserve cautious']=RES; Z['SHRIX cautious']=CAT; Z['exchange trend, four speeds']=M4; Z['fund trend, four speeds']=R4; Z.to_csv('../out/daily.csv',float_format='%.8f',index_label='date')
for k,v in f(O).items():
    if k=='company limits':
        for n,z in v.items(): [print(n,q,{a_:b_ for a_,b_ in y.items() if a_!='shares_at_peak'}) for q,y in z.items()]
    else: print('##',k,json.dumps(v))
