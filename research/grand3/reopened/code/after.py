"""After the look, description only: engine checks and causes."""
from fund import *
import fund
X={}
# 1. reserve engine against the published figures of FWD-RESERVE2 (10% band, no delay, .15%): 1.4 since 2022, 7.4 since March 2020
x=pairs();h0=dict(x);h0['hb']=x['hb']*0;o2=['BTCUSDT','ETHUSDT'];el=pd.DataFrame(True,x['c'].index,o2);h0['mem']=x['mem'].copy();h0['mem'][o2]=True;h0['liq']=x['liq'].copy();h0['liq'][o2]=True
y=sum(coin(h0,k,*RULE['F'],late=0)[0] for k in o2)/2;y=pd.Series(y,x['c'].index);X['reserve check BTC+ETH, F']=dict(since_2022=mean(y[A:]),since_march_2020=mean(y['2020-03':]))
yl=pd.Series(sum(coin(h0,k,*RULE['L'],late=0)[0] for k in o2)/2,x['c'].index);X['same two coins, L']=dict(since_2022=mean(yl[A:]),since_march_2020=mean(yl['2020-03':]),less_F_since_2022=mean((yl-y)[A:]))
# 2. parts of T3
L30=learner30();new=[c for c in x['c'] if c not in L30 and x['mem'][c].any()]
nh=dict(x);nh['hi']=x['hi']*0-1;base_=run(x,new,'L')[0][A:];a=run(nh,new,'L')[0][A:];b_=run(x,new,'L',kc=0.)[0][A:];c0=run(nh,new,'L',kc=0.)[0][A:]
X['T3 parts']=dict(as_registered=mean(base_),margin_never_runs_dry=mean(a),no_costs=mean(b_),neither=mean(c0))
F0=dict(nh);z=run(nh,new,'F')[0][A:];X['T4 if margin never runs dry, L less F']=mean(a-z)
yy=run(x,new,'L')[3][A:];q=(yy.sum()*100);X['T3 share of coins above zero']=round(float((q[q!=0]>0).mean()),2)
f=(x['F'][new].where((x['mem']&x['ok']&x['liq'])[new])*365);X['median funding of the new coins, % a year, by year']={str(k):round(100*float(v.stack().median()),1) for k,v in f['2020-09':].groupby(f['2020-09':].index.year)}
X['T-bills by year']={str(k):round(36500*float(v.mean()),1) for k,v in TB['2020-09':Z].groupby(TB['2020-09':Z].index.year)}
# 3. DIR-H1: why +8 points on coin pairs became nothing
c,r,F,mem,full,hb=load();S=score(full);C=calls(S).reindex(c.index);yr=lambda s:{str(k):round(100*float(v.sum()),1) for k,v in s[A:].groupby(s[A:].index.year)}
P,_,_=book(C,r,F,mem|True,hb,(1,));X['T1 all contracts, not only the top 100']=dict(sr(P[1][A:]),by_year=yr(P[1]))
d=pd.read_pickle(R+'panel.pkl');SS=d['S'];SV=d['SV'];bad={'BTC','USDC','BUSD','TUSD','PAX','USDP','USDS','USDSB','FDUSD','DAI','UST','USTC','SUSD','AEUR','EURI','EUR','GBP','AUD','PAXG','WBTC','BTCST','XUSD','USD1','BETH','WBETH','BNSOL','STBT'}
k=[s for s in SS if s[:-4] not in bad and not(s[:-4].endswith(('UP','DOWN','BULL','BEAR')) and s[:-4] not in('JUP','SYRUP'))];ix=pd.date_range(SS.index[0],Z);p=SS[k].reindex(ix).ffill(limit=3);lv=(SV[k].reindex(ix).rolling(90,min_periods=60).median()>=1e6).cummax();p=p.where(lv);p=p.loc[:,lv.sum()>=60];rs=p.pct_change(fill_method=None);rs=rs.where(rs<2,0.).clip(lower=-.95).where(p.notna()&p.shift(1).notna())
inv={v:q for q,v in d['map'].items()};fs=pd.DataFrame({s:(d['F'][inv[s]].reindex(ix) if s in inv else pd.Series(np.nan,ix)) for s in p});Cs=calls(score(p));Cs=Cs.where((Cs>=0)|fs.notna(),0.);one=pd.DataFrame(True,ix,p.columns);h15=pd.DataFrame(.0010,ix,p.columns)
P,H,_=book(Cs,rs,fs.fillna(0),one,h15,(0,1));X['old test rebuilt: coin pairs, .15%']=dict(sr(P[1][A:]),by_year=yr(P[1]),coins=p.shape[1]);x1=P[1]
in100=pd.DataFrame({s:(mem[inv[s]].reindex(ix).fillna(False).astype(bool) if s in inv and inv[s] in mem else pd.Series(False,ix)) for s in p})
for nm,mm in(('those with a contract in the top 100',in100),('all others',~in100)):
    P,_,_=book(Cs,rs,fs.fillna(0),mm,h15,(1,));X['old test, only '+nm]=dict(sr(P[1][A:]),by_year=yr(P[1]))
no=~fs.notna();P,_,_=book(Cs.clip(lower=0),rs,fs.fillna(0),one,h15,(1,));X['old test, long only']=dict(sr(P[1][A:]),by_year=yr(P[1]))
# 4. V2-V3 as fall forecast: MINT's size by the forecast of Bitcoin's movement, long run average size kept
from t2 import fore
P_,v=fore();m=M[A:];tb=TB[m.index];e=m-tb;E={}
for n in('past','opt','true'):
    g=P_[n];w=np.exp(g.rolling(365,min_periods=180).median().shift(1)-g).clip(.5,1.5).reindex(M.index).ffill();E[n]=(w*(M-TB[M.index]))[A:]-(.0010*.5*w.diff().abs().fillna(0))[A:]
eq=lambda a,b:dict(zip(('gain','se','p'),[round(q,3) for q in bs([a,a*a,b,b*b],lambda q:36500*e.std()*(q[2]/np.sqrt(q[3]-q[2]**2)-q[0]/np.sqrt(q[1]-q[0]**2)))]))
X['MINT sized by option less by past forecast']=dict(eq(E['past'].values,E['opt'].values),falls_at_equal_swing=[fall(tb+E[n]*e.std()/E[n].std()) for n in('past','opt')],mint_fall=fall(m));X['MINT sized by option less plain MINT']=eq(e.values,E['opt'].values);X['MINT sized by the true movement less plain MINT']=eq(e.values,E['true'].values)
# 5. Holm
import json as J
p=dict(T1=J.load(open(O+'t1.json'))['REGISTERED gain beside MINT, equal swing, since 2022']['p'],T2=J.load(open(O+'t2_cd.json'))['registered']['p'],T3=J.load(open(O+'fund.json'))['REGISTERED T3, L over T-bills']['p'],T4=J.load(open(O+'fund.json'))['REGISTERED T4, L less F']['p']);hm={};mx=0
for i,(k_,v_) in enumerate(sorted(p.items(),key=lambda q:q[1])): mx=max(mx,min(1,v_*(4-i)));hm[k_]=round(mx,3)
X['Holm']=hm
json.dump(X,open(O+'after.json','w'),indent=1);print(json.dumps(X,indent=0).replace('\n',' ').replace('},','},\n'))
