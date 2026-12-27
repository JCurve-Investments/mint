"""When the parts pay, attacks, neighbours, stress, mechanisms M2 and M4, facts of the corrected candidate and its daily series."""
from base4 import *; from base4 import _pl; O={}
M=world(.03); MR=world('actual'); T_=rate(M); p=M.p6[:-1]; n=len(p)
def hold(ma=200,half=.5,brk=.15,one=None):
    X=np.zeros((4,n))
    for h in range(4):
        q=p[h::4]; v=ewsd(np.r_[np.nan,q[1:]/q[:-1]-1]); m=pd.Series(q).rolling(ma).mean().values; low=np.where(np.isnan(m),False,q<m); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; w,_=FB._bk(q,s,v,low,.2,.85,brk,.5,half,True); X[h]=np.repeat(np.r_[0.,w],4)[4-h:][:n]
    return X.mean(0) if one is None else X[one]
w0,w2=W(M,ma=False),W(M); assert np.abs(hold()-w2).max()<1e-12
S=lambda w=w2,**k: ret(go(M,w,**k)); full=S(); R,h=go(M,w2,hours=True); g3=lambda x,a=A,z=Z:[100*float(cagr(x[a:z])),100*float(mdd(x[a:z])),36500*float((x-T_)[a:z].mean())/(100*float((x-T_)[a:z].std())*365**.5)]
# ---- 3. when the parts pay
c_=w2[4*(pd.Timestamp(A)-M.days[0]).days:].mean()/w0[4*(pd.Timestamp(A)-M.days[0]).days:].mean()
P=pd.DataFrame({'Bitcoin trend':full-S(0*w2),'gold trend':full-S(wg=0*M.wg),'200-day rule':full-S(w0),'its timing part':full-S(c_*w0),'crash orders':full-S(crash=0.),'brake':full-S(W(M,brake=False))})[A:Z]
for f,l in((None,'day'),('W','week'),('ME','month')): x=P if f is None else P.resample(f).sum(); O[f'links by {l}']={a+' / '+b:float(x[a].corr(x[b])) for i,a in enumerate(P) for b in list(P)[i+1:]}
q=(1+pd.Series(M.p6[4::4]/M.p6[:-1:4]-1,M.days)[A:Z]).resample('QE').prod()-1; st=pd.Series(np.where(q>.15,'bull',np.where(q<-.15,'bear','sideways')),q.index).reindex(P.index,method='bfill'); st=st.fillna('sideways'); O['points a year in the state']={s:{**{k:36500*float(P[k][st==s].mean()) for k in P},'days':int((st==s).sum())} for s in('bull','sideways','bear')}
cd=KC[A:Z]!=0; O['on crash days, points in total']={**{k:100*float(P[k][cd].sum()) for k in P},'days':int(cd.sum()),'whole account':100*float(full[A:Z][cd].sum())}; top=KC[A:Z].nlargest(20).index; O['on the 20 best crash days, points in total']={k:100*float(P[k][top].sum()) for k in P}
x=S(w0,crash=0.)[A:Z]; O['inside the falls of the form without rule and crash orders']=[dict(start=str(x.index[i].date()),low=str(x.index[j].date()),fall=100*d,**{k:100*float(P[k].iloc[i:j+1].sum()) for k in P}) for i,j,_,d in sorted(FB.episodes(x,.04),key=lambda e:-e[3])[:6]]
# ---- 4. attacks
wl=np.r_[0.,w2[:-1]]; a4={'corrected candidate':S(),'double costs (crash income x .94)':S(mult=2.,k=kd0*.94),'orders 6 hours late':S(wl),'half of the winning crash fills missed (crash income x .26)':S(k=kd0*.26),'no crash income at all, dollars still idle':S(k=kd0*0)}
kz=kd0.copy(); kz2=kd0.copy()
for y in range(2018,2026):
    i=KC[str(y)] if y>=2020 else None
    if i is None: continue
    dd_=i.idxmax(); kz[dd_]-=.05; kz2[dd_]-=.10
a4|={'one filled coin a year goes to zero (.5 of the account)':S(k=kz),'the same with both its orders filled (1.0)':S(k=kz2)}
O['attacks']={k:g3(v)+[*pair((v-full)[A:Z])] for k,v in a4.items()}
rr=ret(go(MR,w2)); O['attacks']['real funding']=g3(rr)+[*pair((rr-full)[A:Z])]
lt=ret(go(M,wl,k=kd0*.26,mult=2.)); O['attacks']['late, double cost and half the winners missed together']=g3(lt)+[*pair((lt-full)[A:Z])]
for lab,x in(('corrected candidate',full),('without rule and crash orders',S(w0,crash=0.)),('real funding',rr)): O[f'{lab}: since 2022, 2015-2019, since Oct 2015']=[g3(x,'2022-01-01'),g3(x,LG,'2019-12-31'),g3(x,LG,'2025-06-30')]
sd=pd.date_range('2020-01-01','2024-07-01',freq='QS'); y0=S(w0,crash=0.); v=np.array([[cagr(full[s:Z])*100,mdd(full[s:Z])*100,cagr(y0[s:Z])*100,mdd(y0[s:Z])*100] for s in sd]); O['start every quarter to mid-2024: candidate return, fall; refined MINT return, fall (lowest, middle, highest)']=np.quantile(v,[0,.5,1],0).T; O['starts with smaller fall than refined MINT']=[int((v[:,1]<v[:,3]-1e-9).sum()),len(v)]
O['neighbours']={f'{m} days, x{hf}':g3(S(hold(m,hf)))+g3(S(hold(m,hf)),LG,'2025-06-30') for m in(100,150,200,250,300) for hf in(.5,0.)}; O['neighbours']|={f'only the book of hour {6*j}':g3(S(hold(one=j)))+g3(S(hold(one=j)),LG,'2025-06-30') for j in range(4)}
# exchange fails
H=h[A:Z+' 23:00']; ex=100*((H.coins_ex+H.dollars.clip(lower=0))/2+.125*(-H.contract).clip(lower=0)); cr=100*H.crash/3; dday=H.index.floor('D').isin(cd[cd].index); 
O['one exchange fails (nothing back, 25% fall while its half of the short is bare), points of the account']=dict(pair_part_mean=ex.mean(),pair_part_max=ex.max(),with_a_third_of_crash_dollars_mean=(ex+cr).mean(),max=(ex+cr).max(),on_crash_days_mean=(ex+cr)[dday].mean(),on_crash_days_max=(ex+cr)[dday].max(),all_crash_dollars_there_max=(ex+3*cr).max(),two_exchanges_max=(2*ex+3*cr).max())
# ---- 6c. stress
net=(H.coins_ex+H.coins_keep+H.contract); sh_=(-H.contract).clip(lower=0); O['Bitcoin exposure: mean, mean when in, largest; gold mean, largest']=[100*float(x) for x in(net.mean(),net[net>.01].mean(),net.max(),H.gold.mean(),H.gold.max())]
def stress(N,G,s,x,g=0.,book=0,closed=False,exch=False): return 100*(N*x+G*g+(.05*book)+(max(x-.25,0)*s if closed else 0.)+((.24+0.)/2+.10/3*(1 if book==0 else .5) if exch else 0.))
i=net.values.argmax(); st_=dict(average=(float(net.mean()),float(H.gold.mean()),float(sh_.mean())),largest_Bitcoin=(float(net.iloc[i]),float(H.gold.iloc[i]),float(sh_.iloc[i])),largest_joint=(None,None,None)); j=(net*.4+H.gold*.15).values.argmax(); st_['largest_joint']=(float(net.iloc[j]),float(H.gold.iloc[j]),float(sh_.iloc[j])); out_=(0.,float(H.gold[net<.01].max()),float(sh_.max())); st_['trend out']=out_; O['stress states: Bitcoin, gold, short']=st_
O['stress']={nm:{k:stress(*z,**kw) for k,z in st_.items()} for nm,kw in{'Bitcoin -20%':dict(x=.2),'Bitcoin -30%':dict(x=.3),'Bitcoin -50%':dict(x=.5),'Bitcoin -40% and gold -15%':dict(x=.4,g=.15),'crash book full, halved, nothing else':dict(x=0.,book=1),'Bitcoin -50%, crash book full and halved':dict(x=.5,book=1),'Bitcoin -50%, short closed at -25%':dict(x=.5,closed=True),'all: Bitcoin -50%, gold -15%, crash book, short closed':dict(x=.5,g=.15,book=1,closed=True),'all and one exchange lost':dict(x=.5,g=.15,book=1,closed=True,exch=True)}.items()}
# ---- 7. M2, M4
def comp(x,y): return dict(new=g3(x),new2015=g3(x,LG,'2025-06-30'),difference=pair((x-y)[A:Z]),difference2015=pair((x-y)[LG:]))
for f,m,b in(('3%',M,full),('real',MR,rr)):
    R5,h5=go(m,w2,hours=True,S=.275); y=h5[A:Z+' 23:00']; r5=ret(R5); fr=(y.tbills+y.crash+y.dollars.clip(upper=0)); O[f'M2 crash dollars from the pair, {f} funding']=comp(r5,b)|dict(lowest_free_cash=100*float(fr.min()),closed=R5.closed.iloc[-1],lowest_cover=float(R5.cover[A:].min()),lowest_cover_old=float(R.cover[A:].min()),keeper_max=100*float(y.coins_keep.max()),keeper_old=100*float(H.coins_keep.max()),short_max=100*float((-y.contract).max()),bare_loss_short_closed=25*float((-y.contract).max()),bare_old=25*float((-H.contract).max()),gross_bitcoin_old=100*float(sh_.mean()))
for z in(.03,.05,.08): r6=S(zn=z,zg=z); O[f'M4 zone {100*z:.0f} points']=comp(r6,full)|dict(turnover=[float((go(M,w2,zn=z,zg=z)[c][Z]-go(M,w2,zn=z,zg=z)[c][A])/5.48) for c in('turn_btc','turn_gold')])
O['M4 resets every day (zone 0)']=comp(S(zn=0.,zg=0.),full)
zc=dict(mult=1.,cf=0.,slip=0.,sv=0.,coinx=0.,coinf=0.,both=0.,gcost=0.,ffee=0.,gfee=0.); fz=S(**zc); O['costs a year: all, reset part at 2 points']=[100*float(cagr(fz[A:Z])-cagr(full[A:Z])),None]
O['turnover a year: Bitcoin, gold (one side, x account)']=[float((R[c][Z]-R[c][A])/5.48) for c in('turn_btc','turn_gold')]; tb=O['turnover a year: Bitcoin, gold (one side, x account)'][0]; O['resting orders: points a year if the fee is .03 / .05 lower, less break-even .014 to .033']=[100*tb*(s-b)/100 for s in(.03,.05) for b in(.014,.033)]
O['smooth rule on Bitcoin and gold (shown, decides nothing)']=None
# ---- facts of the final series
x=full[A:Z]; L=np.log1p(x); hd=pd.Series(w2.reshape(-1,4).mean(1),M.days)[A:Z]>.001; pid=(hd!=hd.shift()).cumsum(); per_=L.groupby(pid.values).sum(); ph=per_[hd.groupby(pid.values).first().values].sort_values(); m=metrics(x,T_[A:Z]); mo=(1+x).groupby(x.index.to_period('M')).prod()-1
bp=(full-S(0*w2))[A:Z]; bpp=bp.groupby(pid.values).sum()[hd.groupby(pid.values).first().values].sort_values()
O['facts']=dict(m,years={int(y):[100*float((1+v).prod()-1),100*float(mdd(v))] for y,v in x.groupby(x.index.year)},months_up=[int((mo>0).sum()),len(mo)],best5_share=100*float(ph[-5:].sum()/L.sum()),without_best5=100*float(np.expm1((L.sum()-ph[-5:].sum())*365/len(x))),bitcoin_periods=len(ph),best5_share_of_bitcoin_profit=100*float(bpp[-5:].sum()/bpp.sum()),crash_dollars_mean=100*float(H.crash.mean()),moves=float((R.moves[Z]-R.moves[A])/5.48),largest_day_gain=100*float(x.max()))
r15=full[LG:'2025-06-30']; O['facts 2015']={k:v for k,v in metrics(r15,T_[LG:'2025-06-30']).items()}|dict(years={int(y):[100*float((1+v).prod()-1),100*float(mdd(v))] for y,v in r15.groupby(r15.index.year)})
C=pd.DataFrame({'candidate corrected, 3% funding':full,'candidate corrected, real funding':rr,'without crash orders':S(crash=0.),'without 200-day rule':S(w0),'without both (refined Best MINT, version 2)':y0,'constant smaller Bitcoin size, no rule, with crash orders':S(c_*w0),'M2: crash dollars from the pair':ret(go(M,w2,S=.275)),'T-bills':T_})[LG:]; assert C.index.max()<END and C.notna().all().all(); C.to_csv(OUT4+'daily.csv',float_format='%.8f',index_label='date')
sv=pd.DataFrame(h[A:]); sv.astype('f4').to_parquet(ND+'hours.parquet')
for k,v in O.items():
    if isinstance(v,dict): print(k); [print('   ',a,clean(_pl(b))) for a,b in v.items()]
    else: print(k,clean(_pl(v)))
save4('a5',O)
