"""Part 1: every fall split into exclusive classes that add up; brake and 200-day rule; early exit; worst hours."""
from base import *; import warnings; warnings.filterwarnings('ignore')
CL=['volatility shock','false start, long decline','false start, sideways','one large position turning','gold, losing together','gold alone','costs','funding and interest','side incomes']
def trades(w): on=w>0; s=np.flatnonzero(on&~np.r_[False,on[:-1]]); e=np.flatnonzero(~on&np.r_[False,on[:-1]]); return list(zip(s,np.r_[e,len(w)][:len(s)]))
def classify(W,r,p,per,days,share,gold,costs,fund,side):
    """W books x steps (per steps a day), r step returns, share = weight of one book in the account"""
    n=len(days); day=r.reshape(n,per); rd=np.prod(1+day,1)-1; pd0=np.r_[p[::per]]; sd=pd.Series(ewsd(np.r_[np.nan,pd0[1:]/pd0[:-1]-1]),days); shock=(rd<-2.5*sd.values); ma=pd.Series(pd0).rolling(200).mean().values; low=np.repeat(np.where(np.isnan(ma),False,pd0<ma),per); sh=np.repeat(shock,per)
    X=np.zeros((4,n)); kind=np.zeros(W.shape,int)
    for h in range(len(W)):
        for s,e in trades(W[h]):
            tot=(W[h][s:e]*r[s:e]).sum(); k=(1 if low[s] else 2) if tot<=0 and (e-s)/per<=10 else 3; kind[h,s:e]=k
        g=share*W[h]*r; k=np.where(sh,0,kind[h])
        for c in range(4): X[c]+=(g*((k==c)&(W[h]>0))).reshape(n,per).sum(1)
    b=X.sum(0); O=pd.DataFrame(X.T,days,CL[:4]); O[CL[4]]=np.where((b<0)&(gold<0),gold,0); O[CL[5]]=gold-O[CL[4]]; O[CL[6]]=costs; O[CL[7]]=fund; O[CL[8]]=side; O['book']=0; bk=pd.DataFrame({f'book {h}':(share*W[h]*r).reshape(n,per).sum(1) for h in range(len(W))},days)
    return O.drop(columns='book'),bk,shock
M=real(); m=mint(M); W0=M.books.copy(); _,B0,L0=books(M.p6,ma=False); PM=account(M,m,parts=True,start=None); l,W2,B2,L2=long200(M); P2=account(M,l,parts=True,start=None)
nb=dict(wb=books(M.p6,ma=False,brake=False)[0].mean(0),wg=gold_hold(M,brake=(9.,.5))); PNB=account(M,nb,start=None)
l_nb=dict(wb=books(M.p6,ma=True,brake=False)[0].mean(0),wg=gold_hold(M,brake=(9.,.5))); P2NB=account(M,l_nb,start=None)
G,C,H,dly=mixes(); D=G.index; S={}
def bench_side(P,W,B,L):
    X,bk,sh=classify(W,M.r6,M.p6[:-1],4,M.days,.125,P.gold.values,(P.btc_cost+P.gold_cost+P.resets).values,(P.funding+P.gold_cash).values,0.); X['costs']+=P.total-X.sum(axis=1); return NS(r=P.total,X=X,bk=bk,sh=pd.Series(sh,M.days),wb=P.wb,wg=P.wg,brake=pd.Series(B.mean(0).reshape(-1,4).mean(1),M.days),low=pd.Series(L.mean(0).reshape(-1,4).mean(1),M.days))
S['MINT']=bench_side(PM,W0,B0,books(M.p6)[2]); S['MINT + 200-day']=bench_side(P2,W2,B2,L2)
t6=H.t6; k=(t6>=A20)&(t6<END); pX=H.X.btc().values; rX=np.r_[pX[1:]/pX[:-1]-1,0.]; Wg=H.W_g[:,:]; dd_=H.X.DAYS
gfull=pd.Series(0.,dd_); gfull[D]=G['gold']; f=lambda s:s.reindex(dd_).fillna(0).values
X,bk,sh=classify(Wg,rX,pX,4,dd_,.1125,gfull.values,f(G.costs),f(G['pair, interest']),f(G['crash orders'])); _,Bg,Lg=books(np.r_[pX,pX[-1]]); S['GROWTH']=NS(r=G.sum(axis=1),X=X[A20:],bk=bk[A20:],sh=pd.Series(sh,dd_)[A20:],wb=H.wb_g,wg=H.wg_g.shift(1).fillna(0),brake=pd.Series(Bg.mean(0).reshape(-1,4).mean(1),dd_)[A20:],low=pd.Series(Lg.mean(0).reshape(-1,4).mean(1),dd_)[A20:])
cal=H.R.CAL; px=H.px16; rc=px.pct_change().fillna(0).values; hp=H.w_c_full.shift(1).fillna(0).values; f=lambda s:s.reindex(cal).fillna(0).values
X,bk,sh=classify(hp[None],rc,px.shift(1).bfill().values,1,cal,.3,f(C.gold),f(C.costs),f(C['gold idle interest']),f(C['idle trend money in the reserve']+C.reserve+C.SHRIX+C['crash orders'])); S['CORE']=NS(r=C.sum(axis=1),X=X[A20:],bk=bk[A20:],sh=pd.Series(sh,cal)[A20:],wb=H.wb_c,wg=H.wg_c,brake=H.brake_c,low=H.low_c)
for n,s in S.items(): print(n,'parts add up, largest gap',float((s.X.sum(axis=1)-s.r).abs().max()))
from c1_events import EV
hh=hourly(); hr=hh.c/hh.c.shift(1)-1; rows=[]; hrs=[]; btcd=pd.Series(np.prod(1+M.r6.reshape(-1,4),1)-1,M.days); gd=PM.rg
for n,s in S.items():
    r=s.r[START if n.startswith('MINT') else A20:]; E=episodes(r,.04); 
    if n=='CORE': E+=sorted([e for e in episodes(r,.005) if e[3]<.04],key=lambda e:-e[3])[:5]
    for i,q,j,d in sorted(E,key=lambda e:-e[3]):
        a,b=r.index[i],r.index[q]; w=slice(a,b); x=s.X[w].sum()*100; bk=s.bk[w].sum()*100; loss=x[x<0]
        v=dict(portfolio=n,first_day=str(a.date()),lowest_day=str(b.date()),back_at_high=str(r.index[j].date()) if j<len(r) else 'not by June 2025',fall_pct=100*d,days_down=q-i+1,days_back=j-q if j<len(r) else None,event=EV.get((n,str(a.date())),EV.get(str(a.date()),'')),bitcoin_move_pct=100*(np.prod(1+btcd[w])-1),gold_move_pct=100*(np.prod(1+gd[w])-1),avg_bitcoin_size=s.wb[w].mean(),first_day_bitcoin_size=s.wb[a],avg_gold_size=s.wg[w].mean(),points_bitcoin=x[CL[:4]].sum(),points_gold=x[CL[4:6]].sum(),**{'pts '+k:x[k] for k in CL},**{'pts '+k:float(z) for k,z in bk.items()},main_class=(x[CL[:4]].idxmin() if x[CL[4:6]].sum()>x[CL[:4]].min() else ('gold, losing together' if x[CL[4]]<=x[CL[5]] else 'gold alone')),worst_day=str(r[w].idxmin().date()),worst_day_pct=-100*r[w].min(),brake_share_of_time=s.brake[w].mean(),below_200_share_of_time=s.low[w].mean())
        if n=='MINT': v|=dict(brake_saved_pts=100*float((r-PNB)[w].sum()),rule200_saved_pts=100*float((P2.total-PM.total)[w].sum()))
        if n=='MINT + 200-day': v|=dict(brake_saved_pts=100*float((r-P2NB)[w].sum()),rule200_saved_pts=100*float((P2.total-PM.total)[w].sum()))
        e=(1+r[w]).cumprod(); u=1-e/np.maximum(e.cummax(),1); u=1-e
        if d>=.04:
            t=u.index[(u>=.04).argmax()]; z=slice(t+pd.Timedelta('1D'),t+pd.Timedelta('30D')); v|=dict(day_4pct_reached=str(t.date()),result_next_30_days_pct=100*float((1+r[z]).prod()-1))
        z=hr[a:b+pd.Timedelta('23h')]; wbh=s.wb.reindex(z.index,method='ffill'); g=(z*wbh)*{'MINT':50,'MINT + 200-day':50,'GROWTH':45,'CORE':30}[n]; o=g.nsmallest(5); v|=dict(worst_hour=str(o.index[0]),worst_hour_pts=o.iloc[0],hours_for_half_the_bitcoin_loss=int((g.sort_values().cumsum()>=.5*g.sum()).sum()+1) if g.sum()<0 else None,share_of_loss_at_weekend=float(g[g.index.dayofweek>=5].sum()/g.sum()) if g.sum()<0 else None)
        for t,y in o.items(): hrs.append(dict(portfolio=n,fall=v['first_day'],hour=str(t),bitcoin_pct=100*z[t],size=wbh[t],points=y,volume_note=''))
        rows.append(v)
R=pd.DataFrame(rows); R.to_csv(OUT+'falls_full.csv',index=False,float_format='%.3f'); pd.DataFrame(hrs).drop(columns='volume_note').to_csv(OUT+'falls_worst_hours.csv',index=False,float_format='%.3f')
pd.set_option('display.width',260,'display.max_columns',60,'display.max_rows',200)
print(R[['portfolio','first_day','lowest_day','back_at_high','fall_pct','days_down','days_back','bitcoin_move_pct','gold_move_pct','avg_bitcoin_size','avg_gold_size','main_class','worst_day','worst_day_pct','brake_share_of_time','brake_saved_pts','rule200_saved_pts','result_next_30_days_pct']].round(1).to_string())
Z={}
for n in S:
    q=R[(R.portfolio==n)&(R.fall_pct>=4)]; Z[n]=dict(falls=len(q),points={k:float(q['pts '+k].sum()) for k in CL},main_class=q.main_class.value_counts().to_dict(),five_worst={k:float(q.nlargest(5,'fall_pct')['pts '+k].sum()) for k in CL},books={k:float(q['pts '+k].sum()) for k in('book 0','book 1','book 2','book 3') if 'pts '+k in q}); s=S[n]; a=START if n.startswith('MINT') else A20; Z[n]['whole_history_points_a_year']={k:float(36500*s.X[k][a:].mean()) for k in CL}; Z[n]['next30_after_4pct']=[float(q.result_next_30_days_pct.mean()),float((q.result_next_30_days_pct>0).mean())]
    Z[n]['median_first_day_size']=float(q.first_day_bitcoin_size.median()); Z[n]['median_hours_half']=float(q.hours_for_half_the_bitcoin_loss.median())
json.dump(clean(Z),open(OUT+'classes.json','w'),indent=1); [print(k,clean(v)) for k,v in Z.items()]
