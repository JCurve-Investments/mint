"""All candidates: past, planned, companies. Writes candidates.csv, daily.csv, years.csv, switches.csv."""
from sim import *
M=world(); MR=world('real'); I=allin(M); P=past(M,I); S=shapes(M,I); D=pd.date_range(A,Z); ir=pd.Series(M.ir,DAYS); O={}
# rival: share of refined MINT + 200-day (with T-bills; over 1: borrowed at T-bills + 1.5%) with the same planned typical 5.5-year fall
SG=np.round(np.arange(.04,2.21,.04),2); rv=lambda s:dict(L=s,cheap=s,one=-1.5*max(s-1,0)); BEL=((12.,4.7),(14.,4.6)); N9=list(W_)
def planned(W,FL,EL=None,rivals=True,**k):
    B=k.pop('B',6000); r=run(S,list(W)+([rv(s) for s in SG] if rivals else []),FL=list(FL)+([0]*len(SG) if rivals else []),EL=EL,B=B,**k); n=len(W); g=r[n:]; out=[]
    if rivals: f=np.maximum.accumulate(np.median(g[:,:,1],1)); a=np.median(g[:,:,0],1)
    for o in r[:n]:
        q=summ(o)
        if rivals: q['rival_share']=float(np.interp(q['f5'],f,SG)); q['rival_ret']=float(np.interp(q['f5'],f,a)); q['gain_over_rival']=q['ret']-q['rival_ret']
        out.append(q)
    return out,r
# size of candidate 9: typical fall of CORE at belief 12
q,_=planned([W_['3']],[0]); s9=round(q[0]['rival_share'],2); W_['9']=dict(L=s9,cheap=s9); P['9']=past(M,I,share9=s9,only=['9'])['9']; O['share of the rival']=s9; print('rival share',s9)
free=past(M,I,share9=s9,gross=True); real=past(MR,I,share9=s9); PL={}; FL=[FLOOR.get(n,0) for n in N9]; LS=losses(P); 
for n in FLOOR: LS[n]=LS['5']                     # the floor's own size is applied inside the simulator
LSx=dict(LS); EL=np.array([LS[n] for n in N9])
for mid,sd in BEL: PL[mid],_=planned([W_[n] for n in N9],FL,mid=mid,sd=sd)
DB={mid:planned([W_[n] for n in N9],FL,EL=EL,rivals=False,mid=mid,sd=sd,doubts=True,fail=True)[0] for mid,sd in BEL}
b=pd.Series(M.p[::24],pd.date_range(D0,periods=ND+1)); br=b.shift(-1)/b-1; qr=(1+br[D]).resample('QE').prod()-1; reg=pd.Series(np.where(qr>.15,'bull',np.where(qr<-.15,'bear','sideways')),qr.index); rd=reg.reindex(D,method='bfill'); O['quarters']=reg.value_counts().to_dict()
def periods(z): h=(z.net>.0005).values; return np.cumsum(np.r_[1,h[1:]!=h[:-1]]),h
SMALL={'1':'$10,000','2':'$56,000 with a program ($24,000 by hand, untested)','3':'$50,000','3b':'$2.5 million (fund class)','4':'$56,000 (three exchanges, program)','5':'$56,000 (three exchanges, program)','5b':'$56,000 (three exchanges, program)','6':'$56,000 (three exchanges, program)','7a':'$100,000 (daily resizing of every leg; my estimate)','7b':'$100,000 (daily resizing of every leg; my estimate)','8':'$56,000 (program; small-coin contracts allowed)','9':'$56,000 / share: about $100,000 with a program; $25,000 with funds only'}
CAPA=lambda n:'about $1 to 2 million for the short book (my guess: .25% is $2,500 to $5,000 a new coin); crash orders $10 million' if n=='8' else 'about $10 million (crash orders lose two fifths at $1 million waiting)' if W_[n].get('crash') else 'about $70 million before impact exceeds charged costs'
FEAS={'1':'simple; one exchange holds half the account','2':'two exchanges with Bitcoin as collateral, two coin and two gold funds, a program every 6 hours; right to use contracts unconfirmed','3':'funds in a broker account, orders once a day in New York hours; crash orders need exchanges and a program','3b':'not possible: insurance fund closed to small accounts','4':'as 2, plus 750 or more waiting orders on three exchanges','5':'as 4, but cash is short after an exchange failure (see cash)','5b':'as 4; cash enough','6':'as 5; three more orders a year a book','7a':'as 5, plus resizing of all legs every day; nobody has run it','7b':'as 5, plus resizing of all legs every day; nobody has run it','8':'as 5b, plus margin and listing alerts for new contracts; right to short them unconfirmed','9':'as 2, at a smaller size; or as funds only'}
wd=lambda n:{'1':'trend supported by independent historical evidence; level unconfirmed'}.get(n,'trend supported by independent historical evidence, level unconfirmed; cheaper form confirmed as arithmetic')+('; crash orders promising but unconfirmed' if W_[n].get('crash') else '')+('; reserve promising but unconfirmed' if W_[n].get('res') else '')+('; corrected brake: a fault repaired, no proven gain' if n=='6' else '')+('; floor: arithmetic, untested on new days' if n in FLOOR else '')+('; new contracts promising but unconfirmed (corrected p .14)' if n=='8' else '')+('; 200-day rule cannot tell' if n not in '12' else '')
FW={'1':'too new to count','2':'none','3':'too new to count (original form only)','3b':'too new to count (original form only)','4':'too new to count (original form only)'}
rows=[]; yr=[]; dl={}
for n in N9:
    p=P[n]; x=p.r[D].values; t=ir[D].values; ex=x-t; z=p.z.loc[D]; Q=x[cb(len(x),1000)]; m=(1+p.r[D]).resample('ME').prod()-1; e=np.cumprod(1+x); e0=np.r_[1,e[:-1]]; pk=np.maximum.accumulate(e0); st=stress(z); sA=st.A.values; sB=(st.A+st.gold+st.crash+st.ex).values; roll=(pd.Series(np.r_[1,e]).pct_change(365).dropna()); pid,h=periods(P['5'].z.loc[D] if n in FLOOR else z); L=pd.Series(np.log1p(x)).groupby(pid).sum(); L=L[pd.Series(h).groupby(pid).first().values]; top=L.sort_values()[-5:].sum(); tot=np.log1p(x).sum(); u=np.diff(np.flatnonzero(np.r_[True,e>=np.maximum.accumulate(np.r_[1,e])[1:]-1e-12,True])).max()-1
    y=p.r[D].groupby(D.year).apply(lambda v:100*((1+v).prod()-1)); yr+=[dict(candidate=NAMES[n],year=int(k),part='to 26 June' if k==2025 else 'whole',net=v,fall=fall(p.r[str(k)].loc[:Z].values)) for k,v in y.items()]; dl[NAMES[n]]=p.r[D]
    f5={k:v for k,v in (('ret',0),)}; row=dict(id=n,candidate=NAMES[n],net=cagr(x),net_error=np.std(cagr(Q)),gross=cagr(free[n].r[D]),costs=cagr(free[n].r[D])-cagr(x),net_real_funding=cagr(real[n].r[D]),since_2015_net=np.nan if '3' in n or n in FLOOR else cagr(p.r[LG:Z]),since_2015_fall=np.nan if '3' in n or n in FLOOR else fall(p.r[LG:Z]),fall_closes=fall(x),fall_intraday=lowfall(x,p.low[ND-len(DAYS[DAYS>=T(A)]):][:len(D)]),stressed_fall_A_btc_half=100*max(1-e0*(1-sA)/pk),stressed_fall_B_everything=100*max(1-e0*(1-sB)/pk),swing=100*ex.std()*365**.5,sharpe_over_tbills=ex.mean()/ex.std()*365**.5,worst_day=-100*x.min(),worst_month=-100*m.min(),longest_recovery_days=int(u),positive_years=f'{int((y>0).sum())} of {len(y)}',positive_12_months_pct=100*(roll>0).mean(),positive_months_pct=100*(m>0).mean(),**{f'{k}_quarters':36500*x[(rd==k).values].mean() for k in('bull','sideways','bear')},best5_share_of_profit=100*top/tot,net_without_best5=100*np.expm1((tot-top)*365/len(x)),periods=len(L))
    for mid,_ in BEL:
        q=PL[mid][N9.index(n)]; d=DB[mid][N9.index(n)]; c=f'_b{mid:.0f}'; row|={f'plan_{k}{c}':v for k,v in q.items()}|{f'doubts_{k}{c}':d[k] for k in('ret','lo','hi','f5','f5_1in5','f5_1in20','ret10','f10','f10_1in5','f10_1in20')}
    for c in('exch','keep','gold','res','ins','K','pot','bills','broker'):
        v=100*z[c]*(1 if c in('K','pot','bills','broker','res','ins') or n=='1' else .5); row|={f'hold_{c}_mean':v.mean(),f'hold_{c}_max':v.max()}
    row|={'cash_lowest':100*z.bills.min()} if n not in('1','3','3b') else {}
    row|=dict(loss_one_exchange=100*LSx[n][0],loss_one_keeper=50*z.keep.mean(),loss_one_gold_fund=(100 if n=='1' else 50)*z.gold.mean(),loss_broker_tenth_missing=10*z.broker.mean(),loss_broker_tenth_missing_max=10*z.broker.max(),btc_half_mean=100*sA.mean(),btc_half_max=100*sA.max(),everything_mean=100*sB.mean(),everything_max=100*sB.max(),feasibility=FEAS[n],smallest_account=SMALL[n],capacity=CAPA(n),evidence=wd(n),forward=FW.get(n,'none')); 
    if n in FLOOR: row['loss_one_exchange']=100*(P['5'].z.loc[D].exch*.5+P['5'].z.loc[D].K/3).mul(p.K[-len(DAYS[DAYS>=T(A)]):][:len(D)]).mean(); row['average_size']=p.K[DAYS.get_loc(T(A)):][:len(D)].mean()
    rows.append(row)
Q=pd.DataFrame(rows).set_index('id'); Q.to_csv(OUT+'candidates.csv',float_format='%.2f'); X=pd.DataFrame(dl); X['T-bills']=ir[D]; assert X.index.max()<END and len(X)==2004 and X.notna().all().all(); X.to_csv(OUT+'daily.csv',float_format='%.8f',index_label='date'); Y=pd.DataFrame(yr); Y.to_csv(OUT+'years.csv',index=False,float_format='%.2f')
pd.set_option('display.width',260,'display.max_columns',30,'display.max_rows',300,'display.max_colwidth',30); print(Q.drop(columns=['feasibility','smallest_account','capacity','evidence','forward','candidate']).T.map(lambda v:round(v,2) if isinstance(v,float) else v).to_string()); print(Y.pivot(index='candidate',columns='year',values='net').round(1).to_string())
# switches: contested parts on and off
sw=[]; CS=[('1',0),('2',0),('3',0),('4',0),('5',0),('6',0),('5',.10),('5',.15),('8',0),('8',.10),('8',.15),('9',0)]
for mid,sd in BEL:
    for nm,k in (('base (rule as smaller size, crash .5, shorts full, no doubts)',{}),('200-day rule keeps MINT level (same)',dict(mode='same')),('past edge kept',dict(mode='edge')),('crash orders 0',dict(crash=0.)),('crash orders 1',dict(crash=1.)),('new contracts half',dict(shl=.45)),('new contracts 0',dict(shl=0.)),('doubts',dict(doubts=True)),('doubts and failures',dict(doubts=True,fail=True)),('doubts and failures, crash 0, new contracts 0',dict(doubts=True,fail=True,crash=0.,shl=0.))):
        o,_=planned([W_[n] for n,_ in CS],[f for _,f in CS],EL=np.r_[np.array([LS[n] for n,_ in CS]),np.tile(LS['L'],(len(SG),1))*SG[:,None]],mid=mid,sd=sd,**k)
        for (n,f),q in zip(CS,o): sw.append(dict(belief=mid,switch=nm,candidate=NAMES[n],floor=100*f,**q))
W=pd.DataFrame(sw); W.to_csv(OUT+'switches.csv',index=False,float_format='%.2f'); print(W[W.candidate.isin([NAMES['5'],NAMES['8']])].drop(columns=['lo10','hi10','pos_years','ret10']).round(1).to_string()); O['losses by event']={n:100*v for n,v in LS.items()}; save('s2',O)
