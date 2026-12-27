"""Follow-ups after looking (description): are the warnings more than size? why puts lose; the netted design under the scenarios; final table."""
import io,contextlib,warnings; warnings.filterwarnings('ignore'); from base import *
O={}
import c2_warn as Q
d,Y,gn=Q.d,Q.Y0,Q.gain; k=(d>=T(START))&np.isfinite(Y); hit=(Y>=.04).astype(float); big=(Q.w0.values>=.5)&k
O['only days with Bitcoin at half size or more: chance of a 4% fall, and next 20 days']={'all':[float(hit[big].mean()),float(gn[big].mean())]}|{n:[float(hit[big&s.values.astype(bool)].mean()),float(gn[big&s.values.astype(bool)].mean()),int((big&s.values.astype(bool)).sum())] for n,s in Q.S.items() if (big&s.values.astype(bool)).sum()>100}
O['out of Bitcoin: chance']=float(hit[k&(Q.w0.values==0)].mean())
src=open(__file__.replace('c10_extra','c8_calls')).read(); exec(src[:src.index("O={}; base=b[A:]")].split('"""',2)[2].split('\n',1)[1]); O={**O}
for kk,t in((1.,30),(.8,90)):
    for f in(1.,1/1.133,.8): h,r,_=put(kk,t,f,0.); O[f'put {t} days {kk:.0%}, volatility x{f:.2f}, no spread: payback']=r
up=w[D]>0; O['Bitcoin a day while held / not held, % (what a put on held coins bets against)']=[float(100*(pn/p-1)[D][up].mean()),float(100*(pn/p-1)[D][~up].mean())]
# ---- netted design: coins = trend size, everything else in bills outside the exchange
wd=pd.Series(m['wb'][::4],M.days)[A20:]; gg=pd.Series(np.r_[0,m['wg'][:-1]],M.days)[A20:]; a_=lambda x:[float(100*x.mean()),float(100*x.max())]
O['MINT without the hedged pair, loss average and largest']={'S1':a_(.25*wd),'S3':a_(.2*wd+.075*gg),'S4':[0.,0.],'S6':a_(.5*wd),'S7':[0.,0.],'coins if a leg is lost':a_(.5*wd)}
json.dump(clean(O),open(OUT+'extra.json','w'),indent=1); [print(k_,clean(v)) for k_,v in O.items()]
# ---- the table AP reads
F=pd.read_csv(OUT+'falls_full.csv'); W=json.load(open(OUT+'warnings.json'))['per_fall']
NAME={'volatility shock':'sudden shock','false start, long decline':'false starts in a long decline','false start, sideways':'false starts in a sideways market','one large position turning':'one large Bitcoin position turning','gold, losing together':'gold and Bitcoin losing together','gold alone':'gold alone'}
def why(r):
    s=[]
    if r.brake_share_of_time<.05: s.append('brake never on: the book had not lost 15% yet')
    elif r.fall_pct<4 or not np.isfinite(r.brake_saved_pts): s.append(f'brake on {100*r.brake_share_of_time:.0f}% of the time')
    else: s.append(f'brake on {100*r.brake_share_of_time:.0f}% of the time, saved {r.brake_saved_pts:.1f}'.replace('saved -','cost '))
    if r.below_200_share_of_time<.05: s.append('price above its 200-day average all along')
    else: s.append(f'below the 200-day average {100*r.below_200_share_of_time:.0f}% of the time'+('' if not np.isfinite(r.rule200_saved_pts) else f', rule {"saved" if r.rule200_saved_pts>=0 else "cost"} {abs(r.rule200_saved_pts):.1f}'))
    return '; '.join(s)
NEED={'volatility shock':'the hour of the shock','false start, long decline':'which rise would fail','false start, sideways':'which rise would fail','one large position turning':'the day the rise ended','gold, losing together':'that both would turn in the same days','gold alone':'the day gold turned'}
T_=pd.DataFrame(dict(portfolio=F.portfolio,first_day=F.first_day,lowest_day=F.lowest_day,back_at_high=F.back_at_high,fall_pct=F.fall_pct.round(1),days_down=F.days_down,days_back=F.days_back,what_happened=F.event,held=[f'Bitcoin {100*a:.0f}% and gold {100*b:.0f}% of their halves (average); Bitcoin {100*c_:.0f}% on the first day' for a,b,c_ in zip(F.avg_bitcoin_size,F.avg_gold_size,F.first_day_bitcoin_size)],points_bitcoin=F.points_bitcoin.round(1),points_gold=F.points_gold.round(1),points_costs=F['pts costs'].round(1),points_other=(F['pts funding and interest']+F['pts side incomes']).round(1),book_00=F['pts book 0'].round(1),book_06=F['pts book 1'].round(1),book_12=F['pts book 2'].round(1),book_18=F['pts book 3'].round(1),main_cause=F.main_class.map(NAME),**{k_:F['pts '+k_].round(1) for k_ in NAME},worst_hour_UTC=F.worst_hour,worst_hour_points=F.worst_hour_pts.round(1),protections=[why(r) for r in F.itertuples()],warnings_on_at_the_top=[f"{len(W[a])} of 11" if (p_=='MINT' and a in W) else '' for a,p_ in zip(F.first_day,F.portfolio)],information_needed=F.main_class.map(NEED),result_if_held_30_days_after_4pct=F.result_next_30_days_pct.round(1),selling_at_4pct_for_30_days=['' if not np.isfinite(x) else 'missed a gain' if x>.5 else 'saved a loss' if x<-.5 else 'no difference' for x in F.result_next_30_days_pct]))
T_.loc[T_.portfolio=='CORE',['book_06','book_12','book_18']]=np.nan; T_.to_csv(OUT+'falls_table.csv',index=False); print(T_.iloc[[0,2,41,53]].T.to_string()); print(T_[(T_.portfolio=='MINT')].selling_at_4pct_for_30_days.value_counts()); z=F[F.portfolio=='MINT']; print('MINT brake saved in falls',z.brake_saved_pts.sum(),'200 rule',z.rule200_saved_pts.sum(),'falls with brake under 5% of time',(z.brake_share_of_time<.05).sum(),'falls above 200 all along',(z.below_200_share_of_time<.05).sum())
