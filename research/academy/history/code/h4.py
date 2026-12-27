"""failure map, winners by part, answers for each fall, planted check of the entry test"""
import contextlib,io
from h1 import *
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',300)
with contextlib.redirect_stdout(io.StringIO()): TB,E,F,W,D,CA,rec=main('6'); r2=main('2')
b,k,ma,ev=VER['6']; S,st,_=btc_layers(M,ma,ev); H=S[-1]; lay=S.mean(1); G,GB,gap,vg=gold_layers(M,ev); rg=np.r_[0,I['e'].pg[1:]/I['e'].pg[:-1]-1]; d=D[T0:]*100; qx=d.index.to_period('Q'); bq=pd.Series(np.log1p(dr),DAYS)[T0:].groupby(qx).sum(); gq=pd.Series(np.log1p(rg),DAYS)[T0:].groupby(qx).sum(); bs=np.where(bq>np.log(1.2),'up',np.where(bq<np.log(.8),'down','sideways')); gs=np.where(gq>np.log(1.04),'up',np.where(gq<np.log(.96),'down','sideways'))
Q=d.groupby(qx).sum(); bc=[c for c in D if c.startswith('btc')]; gc=[c for c in D if c.startswith('gold')]
PT=dict([('Bitcoin trend (whole half)',(bc,bs)),('Bitcoin signal, full size',(bc[:1],bs)),('size by swing',(bc[1:2],bs)),('200-day rule',(bc[2:3],bs)),('brake',(bc[3:4],bs)),('cap',(bc[4:5],bs)),('band and zone',(bc[5:],bs)),('gold trend (whole half)',(gc,gs)),('costs',(['cost'],bs)),('crash orders',(['crash'],bs)),('funding at 3%',(['funding'],bs))]); R=[]
def runs(m): return len(spells(np.asarray(m)))
def word(t): return 'succeeds' if t>2 else 'fails' if t<-2 else 'mixed'
for nm,(c,s) in PT.items():
    x=Q[c].sum(1).values
    if nm=='crash orders': s=np.where(Q.index<pd.Period('2020Q1'),'none',s)
    for z in('up','sideways','down'):
        y=x[s==z]; t=y.mean()/(y.std(ddof=1)/len(y)**.5+1e-12); R.append(dict(part=nm,market=z,quarters=len(y),runs=runs(s==z),points_a_quarter=y.mean(),share_good=(y>0).mean(),worst=y.min(),t=t,word=word(t)))
R=pd.DataFrame(R); R.round(2).to_csv(HO+'failure_map.csv',index=False); print(R.round(2).to_string()); print('quarters',pd.Series(bs).value_counts().to_dict(),pd.Series(gs).value_counts().to_dict())
def ev_(on,x,nm,gapd=0):
    L=[]; 
    for a,z in spells(on): L.append(dict(what=nm,start=str(DAYS[a].date()),days=z-a,points=100*x[a:z].sum(),bitcoin_move=100*(P1[min(z,ND-1)]/P1[a]-1)))
    return pd.DataFrame(L)
P1=p6[::4]; dd=lambda k_:(.5*(lay[k_]-lay[k_-1])*r6).reshape(-1,4).sum(1); EV=[]
for nm,arr,k_ in(('200-day rule cutting',(lay[1]-lay[2]),2),('brake cutting',(lay[2]-lay[3]),3)):
    on=(arr.reshape(-1,4).max(1)>1e-9)&(np.arange(ND)>=T0); on=pd.Series(on).rolling(11,center=True,min_periods=1).max().values>0; x=dd(k_)*(np.arange(ND)>=T0); e=ev_(on,x,nm); EV.append(e); print(nm,'events (joined if under 10 days apart)',len(e),'good',(e.points>0).sum(),'sum',e.points.sum(),'best3',e.points.nlargest(3).sum(),'worst3',e.points.nsmallest(3).sum(),'\n',e.reindex(e.points.abs().sort_values(ascending=False).index).head(6).round(2).to_string())
pd.concat(EV).round(2).to_csv(HO+'safety_events.csv',index=False)
# size by swing: does it earn per unit of risk? daily points per unit of swing, by third of the swing
on=lay[0].reshape(-1,4).mean(1)>0; day_=np.arange(ND)>=T0; z=dr/dv; q=np.quantile(dv[on&day_],[1/3,2/3]); 
for a,m in(('calm',dv<=q[0]),('middle',(dv>q[0])&(dv<q[1])),('wild',dv>=q[1])): u=on&day_&m; print('trend days',a,u.sum(),'Bitcoin a day %.3f%%'%(100*dr[u].mean()),'Sharpe %.2f'%(z[u].mean()*365**.5),'points full size',50*(lay[0].reshape(-1,4).mean(1)*dr)[u].sum(),'held',100*dd(1)[u].sum()+50*(lay[0].reshape(-1,4).mean(1)*dr)[u].sum())
# strangeness of trend: efficiency by month-length trends
kd=pd.Series(M.kd*.1*100,DAYS)['2020':]; kz=kd[kd!=0]; print('crash days',len(kz),'sum of points at 10%',kd.sum(),'losing',(kz<0).sum(),'worst',kz.min(),'best5',kz.nlargest(5).sum(),'by year',kd.groupby(kd.index.year).sum().round(2).to_dict(),'months with income',int((kd.groupby(kd.index.to_period('M')).sum()>0).sum()),'of',66,'clusters',runs(pd.Series(kd!=0).rolling(8,min_periods=1).max().values>0)); v20=pd.Series(dv,DAYS)['2020':]; print('crash income by swing third',kd.groupby(pd.qcut(v20,3,labels=['calm','mid','wild'])).sum().round(2).to_dict())
rs=pd.Series(M.res,DAYS); rs=rs[rs!=0]; rs=rs[rs.index>='2020']; tb=pd.Series(M.ir,DAYS); rm=(rs-tb.reindex(rs.index)).groupby(rs.index.to_period('M')).sum()*100; print('reserve from',rs.index[0],'months',len(rm),'beat bills',(rm>0).sum(),'a year above bills',rm.sum()/len(rm)*12,'worst',rm.min(),str(rm.idxmin()),'second half',rm[len(rm)//2:].mean()*12,'yearly',(100*(rs-tb.reindex(rs.index))).groupby(rs.index.year).sum().round(2).to_dict())
M2=world('real'); X3=ledger(M,I['e']); X4=ledger(M2,I['e']); fr=pd.Series(M2.fund,DAYS)['2020':]*100; qf=fr.groupby(fr.index.to_period('Q')).mean(); e3=X3.L.div(X3.E[:-1],axis=0)['2020':].funding.sum()*100/5.49; e4=X4.L.div(X4.E[:-1],axis=0)['2020':].funding; print('funding real mean',fr.mean(),'median',fr.median(),'quarters below 3%',int((qf<3).sum()),'below 0',int((qf<0).sum()),'of',len(qf),'days below 0',int((fr<0).sum()),'line at 3%',e3,'real',e4.sum()*100/5.49,'short share while trend on/off'); off=lay[-1].reshape(-1,4).mean(1)==0; o=pd.Series(off,DAYS)['2020':]; print('real funding when Bitcoin half is out',fr[o].mean(),'in',fr[~o].mean(),'by year',fr.groupby(fr.index.year).mean().round(1).to_dict())
# 50/50
B=d[bc].sum(1); Gd=d[gc].sum(1); act=(B!=0)&(Gd!=0); n_=((B<0)&(Gd<0)&act).sum(); ex=(B[act]<0).mean()*(Gd[act]<0).mean()*act.sum(); Bq,Gq=Q[bc].sum(1),Q[gc].sum(1); print('days both held',act.sum(),'both lose',n_,'expected',ex,'daily link',B[act].corr(Gd[act]),'quarter link',Bq.corr(Gq),'quarters both lose',((Bq<-.25)&(Gq<-.25)).sum(),'gold gained when Bitcoin half lost',((Bq<0)&(Gq>0)).sum(),'of',(Bq<0).sum(),'swing a year',B.std()*365**.5,Gd.std()*365**.5,'gold points in Bitcoin losing quarters',Gq[Bq<0].sum(),'loss',Bq[Bq<0].sum())
# costs
B1=E[E.part=='bitcoin']; print('costs: short episodes (<10 days)',(B1.days<10).sum(),B1[B1.days<10][['points','costs']].sum().round(2).to_dict(),'long',B1[B1.days>=10][['points','costs']].sum().round(2).to_dict()); print(B1.groupby(pd.cut(B1.days,[0,5,10,30,60,999])).points.agg(['size','sum',lambda x:(x>0).sum()]).round(1).to_string())
# rises by size: waiting
W['kind']=pd.cut(W.rise_pct,[0,20,30,50,999]); print(W.groupby('kind')[['full_half','got','late','out_early','size','rule200','brake','cap']].sum().join(W.groupby('kind').agg(n=('got','size'),missed=('missed','sum'),wait=('wait_days','median'),days=('days','median'))).round(1).to_string())
# winners by part
T_=pd.concat([E]).nlargest(10,'points'); O=[]
for _,x in T_.iterrows():
    if x.part=='bitcoin':
        a=int((T(x.entry)-D0)/pd.Timedelta('6h')); z=n6 if x.exit=='open' else int((T(x.exit)-D0)/pd.Timedelta('6h')); prev=0; o={}
        for i,nm in enumerate(BL): o[nm]=100*(.5*(lay[i]-prev)*r6)[a:z].sum(); prev=lay[i]
        i=a//4; lo=P1[max(i-30,0):i+1].min(); o['costs']=-x.costs; o['price_rise_before_entry_pct']=100*(p[a]/lo-1); 
    else:
        a=DAYS.get_loc(T(x.entry)); z=ND if x.exit=='open' else DAYS.get_loc(T(x.exit)); o={}; prev=0
        for i,nm in enumerate(GLN): o[nm]=50*((G[i]-prev)*rg)[a:z].sum(); prev=G[i]
        o['costs']=-x.costs
    o=dict(episode=x.episode,entry=x.entry[:10],exit=x.exit[:10],days=x.days,points=x.points,given_back=x.given_back,**o); o['check']=o['points']-sum(o.get(c,0) for c in BL+['costs']); O.append(o)
O=pd.DataFrame(O); O.round(2).to_csv(HO+'winners.csv',index=False); print(O.round(2).to_string())
# warnings: what the account earned while each was on (price of obeying it)
hb=H.mean(0)[::4]; m200=pd.Series(P1).rolling(200).mean().values; med=pd.Series(dv).rolling(366,min_periods=1).median().values; WN=dict(price_40pct_over_200d=P1/m200-1>.4,size_big=(hb>.6),trend_90d_strong=np.r_[np.zeros(90,bool),P1[90:]/P1[:-90]-1>.5],swing_high=dv>1.25*med,funding_over_20pct=np.nan_to_num(FN)>.2); tot=D[bc].sum(1).values*100; on_=(hb>0)&day_
for c,f_ in WN.items(): u=f_&on_; hz=np.array([max(-tot[i:i+20].min(),0) for i in range(ND)]); print('warning',c,'held days',u.sum(),'spells',runs(u),'points a held day',tot[u].mean(),'other held days',tot[on_&~f_].mean(),'falls that began with it',F.warnings_on.str.contains(c).sum(),'points',tot[u].sum())
# answers per fall
A_=[]
for _,x in F.iterrows():
    a=DAYS.get_loc(T(x.high)); z=DAYS.get_loc(T(x.low)); mid=[c for c in F if c.startswith('cause')]; sh=-x['cause missing information (shock days)']/x.fall; hs=H.mean(0)[4*a:4*z]; rr=r6[4*a:4*z]; ref=.45; act_=50*(hs*rr).sum(); cf=50*(np.minimum(hs,ref)*rr).sum(); prof=100*D.iloc[z:min(z+90,ND)].sum(1).sum(); sp=E[(E.part=='bitcoin')&(pd.to_datetime(E.entry,format='mixed')>=T(x.high))&(pd.to_datetime(E.entry,format='mixed')<T(x.low))]
    A_.append({'high':x.high,'low':x.low,'fall':x.fall,'main cause':x.main_cause.split(' (')[0],'share of shock days':sh,'warnings on':x.warnings_on,'new trades during fall':len(sp),'their points':sp.points.sum(),'too slow: lost before size was halved':x.loss_before_size_was_halved,'too large: saved by a ceiling of .45':cf-act_,'costs':x['part cost'],'gold':sum(x['part '+c] for c in gc),'200-day rule and brake':x['part btc: 200-day rule']+x['part btc: brake'],'account in the 90 days after the low':prof})
A_=pd.DataFrame(A_); A_.round(2).to_csv(HO+'fall_answers.csv',index=False); print(A_.round(2).drop(columns=['warnings on']).to_string()); print(A_.select_dtypes('number').sum().round(1).to_string())
hx=H.mean(0); print('ceiling .45 over all days, points a year given up',50*((hx-np.minimum(hx,.45))*r6)[T6:].sum()/YR)
# robustness: missed rises v6; lockouts v2
print('v2 falls',len(r2[2]),'sum',r2[2].fall.sum(),r2[2].main_cause.value_counts().to_dict(),r2[2][[c for c in r2[2] if c.startswith('cause')]].sum().round(1).to_dict(),'\nrises',len(r2[3]),r2[3].missed.sum())
S2,s2,_=btc_layers(M,False,False); lk=(S2[0]>0)&(S2[-1]==0); print('v2 books shut out, days a book since Oct 2015',lk[:,T6:].sum(1)/4,'points missed',12.5*((S2[4]-S2[5])*lk*r6)[:,T6:].sum()); lk6=(S[0]>0)&(H==0); print('v6',lk6[:,T6:].sum(1)/4)
