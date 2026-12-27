"""Part 3b: the hedged pair in fast rises and in crashes; CORE's joint exposure on five bad spells."""
from base import *; import warnings; warnings.filterwarnings('ignore')
M=real(); m=mint(M); l,W2,_,_=long200(M); G,Cp,H,dly=mixes(); O={}; hh=hourly()[START:]; n=len(hh); hi,lo,c=hh.h.values,hh.l.values,hh.c.values; op=np.r_[c[0],c[:-1]]
w=pd.Series(m['wb'],M.t6[:-1]).reindex(hh.index,method='ffill').values; short=np.maximum(.375-.5*w,0)      # short contracts left after netting, share of the account; cash beside it .125
from numpy.lib.stride_tricks import sliding_window_view as sw
P={}
for k in(1,4,24,72,168):
    up=np.full(n,np.nan); up[:n-k+1]=sw(hi,k).max(1); up=up/op-1; ok=np.isfinite(up); need=100*short*np.maximum(up,0); nd=need[ok]; full=(short>.37)&ok; clo=ok&(short>0)&(.125-short*up<.01*short*(1+up))
    P[f'{k} hours']=dict(largest_rise_any=100*np.nanmax(up),largest_rise_when_fully_short=100*up[full].max(),when=str(hh.index[np.flatnonzero(full)[np.argmax(up[full])]]),cash_needed_99=np.quantile(nd,.99),cash_needed_999=np.quantile(nd,.999),cash_needed_max=nd.max(),share_of_12_5_used_max=nd.max()/12.5,closed_if_refilled_at_midnight_only=int((clo&(hh.index.hour==0)).sum()),largest_midnight_need=np.nanmax(np.where(hh.index.hour==0,need,np.nan)),starting_hours_closed=int(clo.sum()),separate_days=int(pd.Series(hh.index[clo].normalize()).nunique()),of_hours=int(ok.sum()))
P['share of hours fully short']=float((short>.37).mean()); P['share of hours any short']=float((short>0).mean()); P['rise that closes a full short']=100*(.125/.375-.01)/1.01
O['pair in a fast rise (points of the account, MINT since October 2015)']=P; [print(k,clean(v)) for k,v in P.items()]
# margin set back only once a day at 00:00: lowest distance to closing
r=hh.h.groupby(hh.index.normalize()).cummax()/hh.c.groupby(hh.index.normalize()).transform('first')
# cash rule: how much must stand ready outside if the pair starts with cash a and is topped up every k hours
Q={}
for a in(.05,.075,.10,.125):
    for k in(1,4,24,72):
        up=np.full(n,np.nan); up[:n-k+1]=sw(hi,k).max(1); up=up/op-1; ok=np.isfinite(up); Q[f'cash {100*a:g} points, refilled every {k} h']=int(pd.Series(hh.index[ok&(short>0)&(a-short*up<.01*short*(1+up))].normalize()).nunique())
O['days from which the short would have been closed']=Q; print(Q)
# netting: same Bitcoin, coins used as backing for the contract (one account): needs rise that closes it
O['coins back the contract']='no closing price: a rise adds to the coin what the short loses, as long as the exchange counts coins at 95% or more; closes only if coin value counted falls under the short: at 95% counted and 12.5 points cash a full short survives a rise of '+str(round(100*((.125+.95*.375-.375*1.01)/(.375*1.06-.375*.95*1.0) ),0))+'%'
# ---- crash: short leg closed by the exchange when Bitcoin is x under the day's start
d=hh.index.normalize(); st=pd.Series(op,hh.index).groupby(d).transform('first').values; A={}
for x in(.10,.15,.20,.25,.30):
    hit=lo<=st*(1-x); f=pd.Series(np.flatnonzero(hit)).groupby(pd.Series(d[hit])).first() if hit.any() else []; R=[]
    for day,i in zip(pd.unique(d[hit]),[np.flatnonzero(hit&(d==q))[0] for q in pd.unique(d[hit])]):
        px=st[i]*(1-x); e=i+int((hh.index[i].normalize()+pd.Timedelta('1D')-hh.index[i])/pd.Timedelta('1h'))-1; e=min(e,n-1); e2=min(i+23,n-1); s=short[i]; R.append((str(pd.Timestamp(day).date()),100*s,100*s*(lo[i:e+1].min()/px-1),100*s*(c[e]/px-1),100*s*(c[e2]/px-1)))
    R=pd.DataFrame(R,columns=['day','short','worst_after','day_end','after_24h']); A[f'-{100*x:g}%']=dict(days=len(R),with_short=int((R.short>0).sum()),worst_moment=R.worst_after.min() if len(R) else None,mean_day_end=R.day_end.mean() if len(R) else None,worst_day_end=R.day_end.min() if len(R) else None,mean_24h=R.after_24h.mean() if len(R) else None,worst_24h=R.after_24h.min() if len(R) else None,list=R.nsmallest(3,'worst_after').values.tolist())
O['short closed by the exchange in a crash (points of the account lost or won on the coins left bare)']=A; [print(k,clean(v)) for k,v in A.items()]
# a week without refills or orders from every day: loss if the pair breaks and the price comes back
# ---- CORE and GROWTH on bad spells
Z={}
px=pd.Series(M.p6[:-1:4],M.days); ses=(H.rg!=0)
for nm,(a,b) in {'12-13 March 2020':('2020-03-12','2020-03-13'),'19 May 2021':('2021-05-19','2021-05-19'),'7-10 November 2022':('2022-11-07','2022-11-10'),'5 August 2024':('2024-08-03','2024-08-05'),'26 November 2020':('2020-11-25','2020-11-27'),'5 March 2024':('2024-03-05','2024-03-05'),'7 September 2021':('2021-09-07','2021-09-07')}.items():
    h=hh[a:b+' 23:59']; z=dict(bitcoin_low_pct=100*(h.l.min()/h.o.iloc[0]-1),bitcoin_close_pct=100*(h.c.iloc[-1]/h.o.iloc[0]-1),reserve_open=bool(H.res_open[a:b].any()),core_bitcoin_size=float(H.wb_c[a]),growth_bitcoin_size=float(H.wb_g[a]),gold_size=float(H.wg_c[a]))
    for k,X in(('CORE',Cp),('GROWTH',G)): z[k]={q:round(100*float(v),2) for q,v in X[a:b].sum().items()}|{'total':round(100*float(X[a:b].sum().sum()),2)}
    Z[nm]=z; print(nm,clean(z))
O['bad spells by part']=Z
# hidden link: parts of CORE on its worst 20 days and on Bitcoin's worst 20 days
t=Cp.sum(axis=1); bd=pd.Series(px.pct_change().shift(-1)).reindex(Cp.index)
O['CORE parts, sum over its 20 worst days']=(100*Cp.loc[t.nsmallest(20).index].sum()).to_dict(); O['CORE parts, sum over Bitcoin 20 worst days']=(100*Cp.loc[bd.nsmallest(20).index].sum()).to_dict(); O['CORE links with Bitcoin on all days and on its worst 5% of days']={k:[float(Cp[k].corr(bd)),float(Cp[k][bd<bd.quantile(.05)].mean()*100)] for k in Cp}
O['CORE gross and net Bitcoin, share of the account']=(lambda lg,res:dict(gross_mean=float((lg+res).mean()),gross_max=float((lg+res).max()),net_mean=float(lg.mean()),net_max=float(lg.max()),reserve_open=float(H.res_open.mean())))(.3*H.wb_c,H.res_open.astype(float)*(.2+.3*(1-H.wb_c)))
for k in list(O)[-4:]: print(k,clean(O[k]))
json.dump(clean(O),open(OUT+'margin.json','w'),indent=1)
