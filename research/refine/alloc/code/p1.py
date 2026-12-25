"""Part 1: Bitcoin against gold."""
from common import *; O={}; np.seterr(all='ignore')
M=real(); b,g,r,p=halves(M); chk=(r+.5*b+.5*g)-account(M,mint(M),start=None); O['check: equal money against the bench, points a year']=36500*float(chk[START:].mean()); 
b,g,r=b[START:],g[START:],r[START:]; n=len(b); J=cboot(n); O['halves']={w:dict(btc_sharpe=sh(b[w:]),gold_sharpe=sh(g[w:]),btc_swing=100*b[w:].std()*365**.5,gold_swing=100*g[w:].std()*365**.5,link=float(b[w:].corr(g[w:])),link_week=float(b[w:].resample('W').sum().corr(g[w:].resample('W').sum())),link_month=float(b[w:].resample('ME').sum().corr(g[w:].resample('ME').sum()))) for w in('2015-10','2020')}
se_b,se_g=float(sh(b.values[J]).std()),float(sh(g.values[J]).std()); O['errors of the Sharpes']=[se_b,se_g]
# ---------- gold since 1968, monthly averages; decide on month m, hold from the average of m+1 to that of m+2 (removes the averaging fault)
a=pd.read_csv(ND+'goldm.csv'); a.index=pd.PeriodIndex(a.Date,freq='M'); a=a.Price; a=a['1967-10':]; assert a.index.max()<=pd.Period('2025-06')
t=pd.read_csv(ND+'dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; t=pd.to_numeric(t,errors='coerce').dropna(); t=t[t.index<END]; tm=(t.groupby(t.index.to_period('M')).mean()/1200).reindex(a.index)
rg=a.pct_change(); on=(a.rolling(2).mean()>a.rolling(7).mean()).astype(float); v=np.sqrt((rg**2).ewm(halflife=6).mean())*12**.5*1.22     # averages move less: divide by about .82
def grule(on): w=(on*np.minimum(.12/v,1)).clip(upper=.85); h=w.shift(2).fillna(0); return h*(rg-tm)-(h-h.shift(1)).abs().fillna(0)*.0037-h*.004/12,h
L={}; tr,h=grule(on); hold,h1=grule(on*0+1)
def ms(x): x=x.dropna(); y=x.values; q=np.random.default_rng(3).integers(0,len(y)-24+1,(2000,len(y)//24))[...,None]+np.arange(24); q=q.reshape(2000,-1); s=lambda z:z.mean(-1)/z.std(-1)*12**.5; return dict(sharpe=float(s(y)),se=float(s(y[q]).std()),excess_points=1200*float(y.mean()))
for nm,(u,w) in {'1968-74 (gold set free)':('1968-06','1974-12'),'1975-Sep 2015 (used)':('1975-01','2015-09'),'1980-2001 (long decline)':('1980-01','2001-12'),'Oct 2015-Jun 2025':('2015-10','2025-06')}.items(): L[nm]=dict(trend=ms(tr[u:w]),always=ms(hold[u:w]),difference=ms((tr-hold*(h[u:w].mean()/h1[u:w].mean()))[u:w]),held=float((h[u:w]>0).mean()))
gd=pd.Series(M.pg,M.days)[START:]; L['daily gold half, same months']=sh(g); O['gold since 1968']=L
# ---------- Bitcoin before the design years: same rule on daily closes July 2010 - Sep 2015
q=pd.read_csv(RAW+'/income/cm_btc.csv',parse_dates=['d']).set_index('d').p; q=q['2011':'2015-09']; sg,sz=panel_base(q.values,365,'coin'); e=pd.Series(panel_ret(q.values,sg*sz,'coin'),q.index)[60:]; O['Bitcoin rule 2011 to Sep 2015, daily, no pair']=dict(sharpe=sh(e),se=float(sh(e.values[cboot(len(e),1000)]).std()),note='price of a tiny market, not used in the belief')
# ---------- beliefs
def comb(*z): w=[1/s**2 for _,s in z]; return sum(m*q for (m,_),q in zip(z,w))/sum(w),sum(w)**-.5
gp=L['1975-Sep 2015 (used)']['trend']; out_b=(.50,.35); out_g=comb((.30,.20),(gp['sharpe'],gp['se'])); rb=(sh(b),se_b*2**.5); rgg=(sh(g),se_g*2**.5); mid_b,mid_g=comb(out_b,rb),comb(out_g,rgg)
sB,sG=b.std()*365**.5,g.std()*365**.5; rho=float(b.corr(g)); C=np.array([[1,rho],[rho,1]]); SW=float(np.sqrt((.5*sB)**2+(.5*sG)**2+2*rho*.25*sB*sG)); bill=float(r['2020':].mean()*365)
g14=np.log(1.14)-bill+SW**2/2; f=g14/(.5*sB*mid_b[0]+.5*sG*mid_g[0]); O['MINT swing']=100*SW; O['planning factor']=f
BEL={'middle':(mid_b,mid_g),'planning':((mid_b[0]*f,mid_b[1]*f),(mid_g[0]*f,mid_g[1]*f)),'outside view only':(out_b,out_g),'sceptic .3 and .3':((.3,.2),(.3,.2)),'record at its word':((rb[0],se_b),(rgg[0],se_g))}; O['beliefs (mean, sd) Bitcoin, gold']=BEL
X=np.round(np.arange(0,1.0001,.01),2); sw=lambda x:np.sqrt((x*sB)**2+((1-x)*sG)**2+2*rho*x*(1-x)*sB*sG)
def pts(x,Sb,Sg,fin=.005): k=SW/sw(x); return 100*(k*(x*sB*Sb+(1-x)*sG*Sg)-np.maximum(k-1,0)*fin)   # points above T-bills at MINT's swing
def norisk(x): return x*sB/(x*sB+(1-x)*sG)
O['equal risk split']=eqr=float(sG/(sB+sG)); names={'gold only':0.,'equal risk':round(eqr,2),'40/60':.4,'equal money':.5,'60/40':.6,'70/30':.7,'Bitcoin only':1.}
# ratio of Sharpes at which each split is best
def ratio(x): wb,wg=x*sB,(1-x)*sG; return float((wb+rho*wg)/(wg+rho*wb))
O['Sharpe ratio Bitcoin/gold at which a split is best']={f'{x:.2f}':ratio(x) for x in(.15,round(eqr,2),.3,.35,.4,.45,.5,.55,.6,.7,.8)}
rng=np.random.default_rng(1); Z=rng.standard_normal((20000,2)); D={}; reg_={}
for nm,((mb,sb_),(mg,sg_)) in BEL.items():
  for fin in(.005,.015):
    S=np.c_[mb+sb_*Z[:,0],mg+sg_*Z[:,1]]; P=np.array([pts(x,S[:,0],S[:,1],fin) for x in X]); best=P.max(0); m=P.mean(1); i=int(m.argmax()); e=P[50]; ch=(P>e).mean(1); z80=(Z**2).sum(1)<=3.219
    d=D[f'{nm}, financing +{100*fin:.1f}%']=dict(best=X[i],points_best=m[i],points_equal_money=m[50],loss_equal_money=m[i]-m[50],loss={q:m[i]-m[int(round(100*x))] for q,x in names.items()},within_half_point=[float(X[m>m[i]-.5].min()),float(X[m>m[i]-.5].max())],cannot_tell_from_equal=[float(X[(ch>.1)&(ch<.9)|(X==.5)].min()),float(X[(ch>.1)&(ch<.9)|(X==.5)].max())],chance_better_than_equal={q:ch[int(round(100*x))] for q,x in names.items() if x!=.5},worst_regret_80={q:float((best-P[int(round(100*x))])[z80].max()) for q,x in names.items()})
    rr=np.array([(best-P[j])[z80].max() for j in range(len(X))]); d['robust split']=float(X[rr.argmin()]); d['robust regret']=float(rr.min()); wc=np.array([P[j][z80].min() for j in range(len(X))]); d['best worst case split']=float(X[wc.argmax()]); d['worst case points']={q:float(wc[int(round(100*x))]) for q,x in names.items()}; reg_[nm,fin]=d
O['decision']=D
O['shrunk book (fall target under MINT, no borrowing): best split and loss of equal money']={nm:(lambda m:[float(X[m.argmax()]),float(m.max()-m[50])])(np.array([pts(x,v[0][0],v[1][0],0.) for x in X])) for nm,v in BEL.items()}
O['ratio of Sharpes for equal money if the link were']={str(q):float((sB+q*sG)/(sG+q*sB)) for q in(-.2,0.,.07,.2,.3,.5)}
# ---------- schemes on the record
def adapt(fn,win=365):
    d=b.index; x=pd.Series(np.nan,d)
    for t0 in d[(d.day==1)]:
        i=d.get_loc(t0)
        if i>=win: x.iloc[i]=fn(b.values[i-win:i],g.values[i-win:i])
    return x.ffill()
iv=lambda u,v_:v_.std()/(u.std()+v_.std()); down=lambda z:np.sqrt((np.minimum(z,0)**2).mean()); es=lambda z:-np.sort(z)[:max(1,len(z)//20)].mean()
def link(u,v_,Sb=mid_b[0],Sg=mid_g[0]): c=np.corrcoef(u,v_)[0,1]; w=np.linalg.solve([[1,c],[c,1]],[Sb,Sg]); w=np.maximum(w,0)/np.array([u.std(),v_.std()]); return w[0]/w.sum()
stt=lambda fn:pd.Series(fn(b[:'2019'].values,g[:'2019'].values),b.index); rob=D['middle, financing +0.5%']['robust split']; inv=lambda h:(lambda u,v_:h(v_)/(h(u)+h(v_)))
SC={'equal risk, static':stt(iv),'equal risk, moving':adapt(iv),'link-aware, static':stt(link),'link-aware, moving':adapt(link),'downside, moving':adapt(inv(down)),'expected shortfall, moving':adapt(inv(es)),'robust, static':pd.Series(rob,b.index),'40/60':pd.Series(.4,b.index),'60/40':pd.Series(.6,b.index)}
V={}
def eqfall(e,rr,target,fin=.005): return solve(lambda k:mdd(rr+k*e-max(k-1,0)*fin/365),target,.02,8)
for w in('2020-01-01','2016-10-01'):
    bb,gg,rr=b[w:].values,g[w:].values,r[w:].values; base=.5*bb+.5*gg; JJ=cboot(len(bb)); JS=JJ[:300]; ps=[]
    for nm,x in SC.items():
        x=x[w:].values; e=x*bb+(1-x)*gg; tc=np.abs(np.diff(x,prepend=x[0]))*.0015; e=e-tc; k=base.std()/e.std(); d=k*e-base-max(k-1,0)*.005/365; z=36500*d[JJ].mean(1); B0=mdd(rr+base); kf=eqfall(e,rr,B0); ef=[]
        for j in JS: kk=eqfall(e[j],rr[j],mdd(rr[j]+base[j])); ef.append(cagr(rr[j]+kk*e[j]-max(kk-1,0)*.005/365)-cagr(rr[j]+base[j]))
        q=V[f'{nm} | {w[:4]}']=dict(split=float(x.mean()),split_range=[float(x.min()),float(x.max())],size=float(k),sharpe=sh(e),equal_money_sharpe=sh(base),same_swing=36500*float(d.mean()),se=float(z.std()),p=float((np.abs(z-z.mean())>=abs(36500*d.mean())).mean()),fall_same_swing=100*float(mdd(rr+k*e-max(k-1,0)*.005/365)),fall_equal_money=100*float(B0),same_fall=100*float(cagr(rr+kf*e-max(kf-1,0)*.005/365)-cagr(rr+base)),same_fall_90=[100*float(np.quantile(ef,a)) for a in(.05,.95)]); ps.append(q['p'])
    for nm,h_ in zip(SC,holm(ps)): V[f'{nm} | {w[:4]}']['holm']=float(h_)
O['schemes']=V
# planted: gold half given +.6 Sharpe, and an empty one (halves' means set so that all splits are equal)
bb,gg=b['2020':].values,g['2020':].values; JJ=cboot(len(bb)); pl={}
for nm,(Sb,Sg) in {'planted: gold Sharpe 2, Bitcoin .5':(.5,2.),'empty: rewards make equal money and equal risk equal':(None,None)}.items():
    ub,ug=bb-bb.mean(),gg-gg.mean(); x=.26; k=(.5*ub+.5*ug).std()/(x*ub+(1-x)*ug).std()
    if Sb is None: Sg=.5; Sb=Sg*ug.std()*((1-x)*k-.5)/(ub.std()*(.5-x*k))
    ub=ub+Sb*ub.std()/365**.5; ug=ug+Sg*ug.std()/365**.5; d=k*(x*ub+(1-x)*ug)-(.5*ub+.5*ug); z=36500*d[JJ].mean(1); pl[nm]=dict(gain=36500*d.mean(),se=z.std(),t=36500*d.mean()/z.std())
O['planted']=pl
# ---------- other markets
PN=panel(); R_={}; 
for k_,(s,ppy,kind) in PN.items():
    sg_,sz=panel_base(s.values,ppy,kind); x=pd.Series(panel_ret(s.values,sg_*sz,kind),s.index); x[:210 if ppy==252 else 40]=np.nan; R_[k_]=x
R_=pd.DataFrame(R_)['2005':]; R_=R_[R_.index.dayofweek<5]; tt=(t/36500).reindex(R_.index,method='ffill')
SD=R_.std(); ok=[c for c in R_ if SD[c]>0 and R_[c].notna().sum()>1000]; R_=R_[ok]; SDv=R_.std().values; cols=list(R_.columns); coin=[c for c in cols if c.startswith('c_')]; oth=[c for c in cols if not c.startswith('c_')]
def pairs(A,B_): return [(i,j) for i in A for j in B_ if i!=j and SD[i]>=2*SD[j]]
def pdiff(X_,PQ,full=False):
    mu=np.nanmean(X_,0)*(252**.5); s=np.nanstd(X_,0); Zz=np.nan_to_num((X_-np.nanmean(X_,0))/s); cc=Zz.T@Zz/np.maximum((~np.isnan(X_)).T.astype(float)@(~np.isnan(X_)).astype(float),1); I=np.array([cols.index(i) for i,_ in PQ]); Q=np.array([cols.index(j) for _,j in PQ]); c=cc[I,Q]; S1,S2=mu[I]/s[I],mu[Q]/s[Q]; em=(s[I]*S1+s[Q]*S2)/np.sqrt(s[I]**2+s[Q]**2+2*c*s[I]*s[Q]); er=(S1+S2)/np.sqrt(2+2*c); return (float(np.nanmean(em-er)),float(np.nanmean(S1)),float(np.nanmean(S2)),float(np.nanmean(em>er)),float(np.nanmean(s[I]/s[Q])))
OM={}
for nm,(A,B_,st) in {'coins with other markets (2019 on)':(coin,oth,'2019'),'other markets among themselves (2005 on)':(oth,oth,'2005')}.items():
    X_=R_[st:].values; PQ=pairs(A,B_); d=pdiff(X_,PQ); bo=[pdiff(X_[j],PQ)[0] for j in cboot(len(X_),200,63,5)]; OM[nm]=dict(pairs=len(PQ),markets=len(set(sum(map(list,PQ),[]))),sharpe_equal_money_minus_equal_risk=d[0],se=float(np.std(bo)),wild_sharpe=d[1],calm_sharpe=d[2],share_better=d[3],swing_ratio=d[4])
O['other markets']=OM; save('p1',O); print(json.dumps(clean({k:v for k,v in O.items() if k!='schemes'}),indent=0)); print(pd.DataFrame(V).T.drop(columns=['split_range']).to_string())
