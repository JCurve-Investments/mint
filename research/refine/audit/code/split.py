"""Profit split by source, market state, year and trade length, and links of the parts in good and bad times. Description only, no selection.
Parts: MINT from bench account() on the gold fund's closes, record costs; GROWTH and CORE from falls/base.mixes(). 'cheaper form' = refined less original candidate series. Points a year on the account, simple sums of daily returns, T-bills included unless said."""
import sys,os; os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/refine/final/code')
from lib import *
OA='/home/user/mint/research/refine/audit/out/'; w=slice(A,Z); G,C0,H,dly=FB.mixes(); t=TBl[w]
a=account(MF,dict(wb=m1['wb'],wg=WF),parts=True)[w]; MP=pd.DataFrame({'Bitcoin trend':a.btc,'gold trend':a.gold,'costs of trading':a.btc_cost+a.gold_cost+a.resets,'pair funding less upkeep':a.funding,'interest on idle gold money less fund fee':a.gold_cash})
G=G[w].rename(columns={'gold':'gold trend','costs':'costs of trading','pair, interest':'pair and interest'}); C0=C0[w].rename(columns={'gold':'gold trend','costs':'costs of trading','SHRIX':'insurance fund','reserve':'reserve in funding'})
PT={'MINT':(MP,'Best MINT'),'GROWTH':(G,'GROWTH'),'CORE':(C0,'CORE')}; F={}
for k,(p,n) in PT.items():
    o,r=S['Original '+n][w],S['Refined '+n][w]; q=p.copy(); q['not explained (compounding, gap to record)']=o-q.sum(axis=1); q['cheaper form']=r-o; assert (q.sum(axis=1)-r).abs().max()<1e-12; F[k]=q; print(k,'unexplained a year',round(36500*q.iloc[:,-2].mean(),3),'refined total',round(36500*r.mean(),2))
b6=pd.Series(M3.p6,M3.t6); b6=b6[(b6.index<END)&(b6.index.hour==0)]; br=(b6.shift(-1)/b6-1).reindex(t.index).fillna(0); gr=pd.Series(np.r_[0,MF.pg[1:]/MF.pg[:-1]-1],MF.days).reindex(t.index)
qq_=(1+br).resample('QE').prod()-1; lab=pd.Series(np.where(qq_>.15,'bull',np.where(qq_<-.15,'bear','sideways')),qq_.index); st=pd.Series(lab.reindex(t.index,method='bfill').values,t.index); nq=lab.value_counts().to_dict(); print(nq,st.value_counts().to_dict())
low=(b6<b6.rolling(200).mean()).reindex(t.index)
vol=br.rolling(30).std().shift(1).fillna(br[:30].std()); vt=pd.Series(np.where(vol<=vol.quantile(1/3),'calm',np.where(vol>vol.quantile(2/3),'wild','middle')),t.index)
R=[]; n=len(t)
def cb(x,L=91,B=1000,seed=7): g=np.random.default_rng(seed); m=len(x); i=(g.integers(0,m,(B,m//L+1))[...,None]+np.arange(L))%m; return i.reshape(B,-1)[:,:m]
J=cb(np.arange(n))
def add(book,cut,val,mask,frame):
    m=mask.values.astype(float); d=m.mean()
    for c in list(frame)+['whole account','whole above T-bills']:
        x=(frame[c] if c in frame else frame.sum(axis=1)-(t if 'above' in c else 0)).values; cum=100*(x*m).sum(); z=(x*m)[J].sum(1)/np.maximum(m[J].sum(1),1)
        R.append(dict(book=book,cut=cut,value=val,share_of_days=round(100*d,1),source=c,points_contributed_a_year=36500*(x*m).mean(),pace_inside_a_year=36500*(x*m).sum()/m.sum(),pace_error=36500*z.std(),sum_of_points=cum))
for k,q in F.items():
    add(k,'all','2020 to June 2025',st==st,q)
    for v in('bull','sideways','bear'): add(k,'market state',v,st==v,q)
    for y in range(2020,2026): add(k,'year',str(y),pd.Series(t.index.year==y,t.index),q)
    for v in('calm','middle','wild'): add(k,'Bitcoin swing of the last 30 days',v,vt==v,q)
    add(k,'Bitcoin against its 200-day average','above',~low,q); add(k,'Bitcoin against its 200-day average','below',low,q)
Q=pd.DataFrame(R); Q.to_csv(OA+'profit_split.csv',index=False,float_format='%.2f')
for cut in('all','market state','year'): print(Q[Q.cut==cut].pivot_table(index=['book','source'],columns='value',values='points_contributed_a_year',sort=False).round(1).to_string())
print(Q[(Q.cut=='market state')&Q.source.str.contains('whole')][['book','value','share_of_days','source','pace_inside_a_year','pace_error']].round(1).to_string())
# ---- trade length: every spell of a book in the market; profit = holding x price move, before costs and below: after trading costs of the spell
def spells(h,r,c,d0,step,book,half,scale):
    """h: holding in force during step i (share of its half), r: price move of the step, c: cost share per unit traded"""
    on=h>1e-9; e=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); o=[]; dh=np.abs(np.diff(np.r_[0,h,0.]))
    for i,j in zip(e[::2],e[1::2]): o.append(dict(book=book,half=half,start=d0[i],days=(j-i)*step,open_at_end=j==len(h),points=100*scale*(h[i:j]*r[i:j]).sum(),cost=100*scale*(dh[i:j+1]*np.r_[c[i:j],c[j-1]]).sum()))
    return o
T6=pd.DatetimeIndex(M3.t6[:-1]); k6=(T6>=A)&(T6<pd.Timestamp(Z)+pd.Timedelta('1D')); cc=(.0008+.02*np.nan_to_num(btc_vol(M3),nan=.04)); B4=btc_hold(M3) is not None and M3.books; X4=FB.long200(M3)[1]; O=[]
gw=pd.Series(WF,MF.days).shift(1).fillna(0)[w].values; gc=(.0032+.02*np.nan_to_num(gold_vol(MF),nan=.01)); gc=pd.Series(gc,MF.days)[w].values
for nm,W4,sc in(('MINT',B4,1.),('GROWTH',X4,.9)):
    for j in range(4): O+=spells(W4[j][k6],M3.r6[k6],cc[k6],T6[k6],.25,nm,'Bitcoin',.5*sc/4)
    O+=spells(gw,gr.values,gc,t.index,1.,nm,'gold',.5*sc)
hc,gwc=H.wb_c[w].values,H.wg_c[w].values; pr=H.px16.pct_change().fillna(0).reindex(t.index).values; vb=H.R.ewv(H.R.at(16)).reindex(t.index).fillna(.04).values
O+=spells(hc,pr,.0005+.02*vb,t.index,1.,'CORE','Bitcoin',.3)+spells(gwc,H.rg[w].values,np.full(n,.0005),t.index,1.,'CORE','gold',.3); O=pd.DataFrame(O); O.to_csv(OA+'trades_by_length_raw.csv',index=False,float_format='%.4f')
O['length']=pd.cut(O.days,[0,7,30,60,120,9999],labels=['up to 7 days','8 to 30','31 to 60','61 to 120','over 120']); O['net']=O.points-O.cost; O['win']=O.net>0; yr=n/365
E=O.groupby(['book','half','length'],observed=True).agg(trades=('net','size'),won_pct=('win',lambda s:100*s.mean()),gross_points_a_year=('points',lambda s:s.sum()/yr),cost_a_year=('cost',lambda s:s.sum()/yr),net_points_a_year=('net',lambda s:s.sum()/yr),average_trade=('net','mean'),best_trade=('net','max'),worst_trade=('net','min')).reset_index(); E.to_csv(OA+'profit_by_trade_length.csv',index=False,float_format='%.2f'); print(E.round(2).to_string())
chk={k:[round(float(O[(O.book==k)&(O.half==h)].points.sum()/yr),2),round(36500*float(F[k][c].mean()),2)] for k in F for h,c in(('Bitcoin','Bitcoin trend'),)}; chk|={k+' gold':[round(float(O[(O.book==k)&(O.half=='gold')].points.sum()/yr),2),round(36500*float(F[k]['gold trend'].mean()),2)] for k in F}; print('spells against parts',chk)
# ---- links
L=[]
def corr_err(x,y,m,B=600,Ln=21):
    x,y=x[m],y[m]; k=len(x); 
    if k<40 or x.std()<1e-9 or y.std()<1e-9: return np.nan,np.nan
    g=np.random.default_rng(5); i=((g.integers(0,k,(B,k//Ln+1))[...,None]+np.arange(Ln))%k).reshape(B,-1)[:,:k]; u,v=x[i],y[i]; u=u-u.mean(1)[:,None]; v=v-v.mean(1)[:,None]; return float(np.corrcoef(x,y)[0,1]),float(np.nanstd((u*v).sum(1)/np.sqrt((u*u).sum(1)*(v*v).sum(1))))
for k,q in F.items():
    q=q.drop(columns=['not explained (compounding, gap to record)','cheaper form','costs of trading']).copy()
    if k=='MINT': q=q.drop(columns='interest on idle gold money less fund fee')
    q['Bitcoin price'],q['gold price']=br,gr; tot=S['Refined '+PT[k][1]][w]; fall=pd.Series(False,t.index)
    for i,lo,j,dep in FB.episodes(tot,.04): fall.iloc[i:lo+1]=True
    wk=q.rolling(5).sum(); u={'all days':st==st,'bull quarters':st=='bull','sideways quarters':st=='sideways','bear quarters':st=='bear','inside its own falls of 4% and over':fall,'outside them':~fall}
    cs=list(q)
    for i,x in enumerate(cs):
        for y in cs[i+1:]:
            for nm,m in u.items():
                c1,e1=corr_err(q[x].values,q[y].values,m.values); c5=float(wk[x][m].corr(wk[y][m])); L.append(dict(book=k,one=x,other=y,when=nm,days=int(m.sum()),link_daily=c1,error=e1,link_5_day_sums=c5))
    print(k,'days in falls',int(fall.sum()))
L=pd.DataFrame(L); L.to_csv(OA+'links_good_bad.csv',index=False,float_format='%.3f'); print(L[L.one.isin(['Bitcoin trend'])&L.other.isin(['gold trend','crash orders','reserve in funding','insurance fund'])|(L.one=='Bitcoin price')].round(2).to_string())
# what each part made on the worst twentieth of days and in falls
V=[]
for k,q in F.items():
    tot=q.sum(axis=1); bad=tot<=tot.quantile(.05); fall=pd.Series(False,t.index); [fall.iloc.__setitem__(slice(i,lo+1),True) for i,lo,j,d in FB.episodes(tot,.04)]
    for nm,m in(('worst twentieth of days',bad),('inside falls of 4% and over',fall)):
        for c in q: V.append(dict(book=k,when=nm,days=int(m.sum()),part=c,points_sum=100*float(q[c][m].sum()),share_of_loss=100*float(q[c][m].sum()/tot[m].sum())))
V=pd.DataFrame(V); V.to_csv(OA+'parts_on_bad_days.csv',index=False,float_format='%.2f'); print(V.pivot_table(index=['book','part'],columns='when',values='share_of_loss',sort=False).round(0).to_string())
