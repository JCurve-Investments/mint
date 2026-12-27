"""Ablation of Refined GROWTH and Refined CORE, parts alone, low funding rule inside the full ledger."""
from lib import *
O={}; T_=TBl[A:Z]; G,Cp,H,_=FB.mixes(); R=H.R
FIN=dict(kap=.16,trig=.05,settle=1,fs=.0005,cfee=.0025,coll=2,every=24,off=0)
def market(f): MG=real(f); gl=H.X.gld(); gl=gl*np.exp(.004/365*(gl.index-gl.index[0]).days.values); MG.pg=gl.reindex(MG.days,method='ffill').values; MG.dec=MG.days.isin(gl.index); return MG
MG,MGr=market(.03),market('actual'); wb=np.asarray(H.wb6_g); wg=H.X.gold_hold().reindex(MG.days).fillna(0).values
W=lambda **k:FB.books(MG.p6,**k)[0].mean(0)
tr=lambda b,g,M=MG,**k:run(M,b,g,**(FIN|k))[1][A:Z]
k_=KC[A:Z]; z0=0*wb; zg=0*wg; base=.9*tr(wb,wg)+k_; ref=S['Refined GROWTH'][A:Z]; print('rebuild against the candidate, points a year',36500*float((base-ref).mean()),100*float((base-ref).abs().max()))
led=lambda v,M=MG:K.ledger(M,wb,wg,v).total[A:Z]; best=K.VARIANTS['best']
LOSS=dict(co=17.,bt=24.6)
G_={'Bitcoin trend':.9*tr(z0,wg)+k_,'gold trend':.9*tr(wb,zg)+k_,'200-day rule':.9*tr(W(ma=False),wg)+k_,'brake (both halves)':.9*tr(W(brake=False),gold_hold(MG,brake=(9.,.5)))+k_,'hedged pair (contracts and T-bills instead), 3% funding':base+.9*(led('simple')-led('best')),'hedged pair, real funding':None,'crash orders (T-bills instead)':base-k_+.1*T_,'cheap gold fund (record cost instead)':.9*tr(wb,wg,gside=.0032,gfee=.004)+k_-.9*pd.Series(np.r_[0,np.abs(np.diff(wg))]*.5*.02*np.nan_to_num(gold_vol(MG)),MG.days)[A:Z],'2% reset zone (daily resets instead)':.9*tr(wb,wg,zone=0.)+k_,'coins as collateral (idle cash instead)':base+.9*(led(best|dict(pair_margin=.125))-led('best')),'cheap pair trades (1% a year instead)':base+.9*(led(best|dict(venue='recorded',upkeep=.01))-led('best')),'spread over companies (one exchange, one keeper each instead)':base}
br=.9*tr(wb,wg,MGr)+k_; G_['hedged pair, real funding']=br+.9*(led('simple',MGr)-led('best',MGr))
CL={'Bitcoin trend':(19,14.),'gold trend':(17,24.6),'hedged pair (contracts and T-bills instead), 3% funding':(20,24.6),'hedged pair, real funding':(20,24.6),'crash orders (T-bills instead)':(19,19.1),'coins as collateral (idle cash instead)':(37,24.6),'spread over companies (one exchange, one keeper each instead)':(39,24.6)}     # largest company, largest -50% day
def row(book,n,x,b,cl,bl):
    m,mb=metrics(x,T_),metrics(b,T_); v=versus(b,x,B=1000,fall=False) if (x-b).abs().max()>1e-9 else dict(same_swing=0.,se=0.); d=(b-x); return dict(book=book,removed=n,net=m['cagr'],fall=m['maxdd'],sharpe=m['sharpe_over_cash'],return_it_adds=mb['cagr']-m['cagr'],fall_it_adds=mb['maxdd']-m['maxdd'],adds_at_equal_swing=v['same_swing'],error=v['se'],since_2022_adds=100*float(cagr(b['2022':])-cagr(x['2022':])),largest_company_loss=cl[0],company_loss_change=bl[0]-cl[0],bitcoin_minus_50=cl[1],minus_50_change=bl[1]-cl[1])
rows=[row('Refined GROWTH','nothing',base,base,(19,24.6),(19,24.6))]+[row('Refined GROWTH',n,x,br if n.endswith('real funding') else base,CL.get(n,(19,24.6)),(19,24.6)) for n,x in G_.items()]
# ---- CORE
hp,wp=H.wb_c[A:Z],H.wg_c[A:Z]; c0=S['Refined CORE'][A:Z]; res,cat=RES[A:Z],CAT[A:Z]; pt={k:v[A:Z]/1. for k,v in Cp.items()}; idle=pt['idle trend money in the reserve']; bl=TB[A:Z]
w1,_,_=FB.reg_w(R,ma=None); nb=w1.shift(1).fillna(0).reindex(D)[A:Z]; rb=R.at(16).pct_change().fillna(0).reindex(D)[A:Z]; vb=R.ewv(R.at(16)).reindex(D)[A:Z].fillna(.04)
no200=c0-pt['Bitcoin trend']-idle+.3*nb*rb+.3*(1-nb)*RES[A:Z]-(.3*nb.diff().abs().fillna(0)-.3*hp.diff().abs().fillna(0))*(.0005+.02*vb)
costb=-(.3*hp.diff().abs().fillna(0)*(.0005+.02*vb)+.3*hp*.0025/365); costg=-(.3*wp.diff().abs().fillna(0)*.0005)
Cc={'Bitcoin trend':c0-pt['Bitcoin trend']-costb-idle+.3*res,'gold trend':c0-pt['gold']-costg-pt['gold idle interest']+.3*bl,'200-day rule':no200,'fund reserve (T-bills instead)':c0-.2*res-idle+.2*bl+.3*(1-hp)*bl,'insurance fund (T-bills instead)':c0-.1*cat+.1*bl,'crash orders (T-bills instead)':c0-k_+.1*bl,'cheaper form (record cost instead)':S['Original CORE'][A:Z],'spread over companies (one keeper each instead)':c0}
CC={'Bitcoin trend':(25,11.),'fund reserve (T-bills instead)':(13,18.2),'gold trend':(25,18.2),'crash orders (T-bills instead)':(25,12.7),'spread over companies (one keeper each instead)':(38,18.2)}
rows+=[row('Refined CORE','nothing',c0,c0,(25,18.2),(25,18.2))]+[row('Refined CORE',n,x,c0,CC.get(n,(25,18.2)),(25,18.2)) for n,x in Cc.items()]
Q=pd.DataFrame(rows); Q.to_csv(OUT+'ablation.csv',index=False,float_format='%.2f'); pd.set_option('display.width',260,'display.max_colwidth',58,'display.max_columns',20); print(Q.round(2).to_string())
# ---- parts alone, whole against sum
def whole(nm,b,parts):
    e={k:(v-0.) for k,v in parts.items()}; tot=b-T_; sm=sum(e.values()); m=metrics(b,T_); f={k:100*float(mdd(T_+v)) for k,v in e.items()}; sw={k:100*float(v.std()*365**.5) for k,v in e.items()}; av={k:36500*float(v.mean()) for k,v in e.items()}; sr={k:av[k]/sw[k] for k in e}
    O[nm]=dict(average_over_tbills=av,sum_of_parts=float(sum(av.values())),whole=36500*float(tot.mean()),fall_alone=f,sum_of_falls=float(sum(f.values())),whole_fall=m['maxdd'],swing_alone=sw,whole_swing=100*float(tot.std()*365**.5),sharpe_alone=sr,sharpe_if_unlinked=float(sum(s**2 for s in sr.values())**.5),whole_sharpe=m['sharpe_over_cash'],links={f'{a} / {c}':float(e[a].corr(e[c])) for i,a in enumerate(e) for c in list(e)[i+1:]}); print(nm,clean(O[nm]))
pair=.9*(tr(z0,zg)-T_); whole('GROWTH',base,{'Bitcoin trend':base-G_['Bitcoin trend'],'gold trend':base-G_['gold trend'],'pair and idle money':pair,'crash orders':k_-.1*T_})
whole('CORE',c0,{'Bitcoin trend':c0-Cc['Bitcoin trend'],'gold trend':c0-Cc['gold trend'],'reserve':c0-Cc['fund reserve (T-bills instead)'],'insurance fund':.1*(cat-bl),'crash orders':k_-.1*bl})
# ---- low funding rule inside the whole ledger, real funding; coin fund fee .25% while on
on=pd.read_csv(OUT+'fund_switch_daily.csv',index_col=0,parse_dates=True).pair_on
for nm,M,(b,g) in(('Refined Best MINT',MA,(m1['wb'],m1['wg'])),('Refined GROWTH, trend part',MGr,(wb,wg))):
    o=on.reindex(M.days).fillna(1.).values
    for fee in(.0005,.0010,.0040):
        v=best|dict(venue=(.0005,fee)); a_=K.ledger(M,b,g,v|dict(design='A')); d_=K.ledger(M,b,g,v|dict(design='DC',pair=o)); d=(d_.total-a_.total)[A:Z]+(a_.coins-d_.coins)[A:Z]*.0025/365; O[f'low funding rule, {nm}, coin fee {100*fee:.2f}%']=dict(gain=36500*float(d.mean()),se=36500*float(d.values[cboot(len(d))].mean(1).std()),fall=[100*float(mdd(a_.total[A:Z])),100*float(mdd(d_.total[A:Z]))],by_year={int(y):100*float(q.sum()) for y,q in d.groupby(d.index.year)}); print(nm,fee,clean(O[f'low funding rule, {nm}, coin fee {100*fee:.2f}%']))
save('p5',O)
