"""Corrected income book: missing contract closes carried at last gap, funding stamp fixed, cost of keeping equal amounts; margin by coin price (mark) not by contract trades."""
import sys;sys.path[:0]=['/home/user/w/r/research/grand/review','/home/user/w/r/research/grand/frontier']
from inc import *; import income as I, json
F,N,P,C,b=load();Z=I.load();f0,p0,v0,s0,t0=Z;R={}
hole=p0.isna()&s0.notna()&p0.ffill().notna()&p0.bfill().notna();x=hole['2020':].sum(axis=1);print('contract holes by day',x[x>0].to_dict())
q=(p0/s0).ffill(limit=5);pf=p0.where(p0.notna(),s0*q);Fa=F.reindex(p0.index)[f0.columns]
def J(r,t=t0):
    d=st(r['2020':]);e=(r-t);d['sharpe']=round(float(e['2020':].mean()/e['2020':].std()*365**.5),2)
    for a,z in (('2020','2021'),('2022','2025'),('2020','2025')): d[f'extra_{a}_{z}']=round(float(100*e[a:z].mean()*365),2)
    return d
r0,_,_=I.book(Z);R['theirs']=J(r0);r1,_,_=I.book((f0,pf,v0,s0,t0));R['hole_fixed']=J(r1);r2,i2,_=I.book((Fa,pf,v0,s0,t0));R['hole_and_stamp_fixed']=J(r2)
r3,_,_=I.book((Fa,pf,v0,s0,t0),cost=.003);R['fixed_cost2']=J(r3)
D2=(F,N,dict(P,c=pf.reindex(P['c'].index)),C,b);o,pt,n,tr=run(D2,trace=True);R['own_code_fixed']=J(o)
o,pt,n,tr=run(D2,lag=2,trace=True);R['own_code_fixed_one_day_later']=J(o)
# keeping amounts equal + realistic: drift trades
o,pt,n,tr=run(D2,trace=True);tr=tr.set_index('date');dr=(tr.w*.75*tr.rs.abs()).groupby(level=0).sum().reindex(r2.index).fillna(0)
rr=r2-.0015*dr;R['fixed_plus_daily_levelling']=J(rr);rr2=r3-.003*dr;R['fixed_plus_daily_levelling_cost2']=J(rr2)
# margin on coin price
h=tr.reset_index();sh=(C['h']/C['c'].shift()-1).stack().rename('sh');sh.index.names=['date','s'];h=h.join(sh,on=['date','s']);h=h[h.date>='2020']
L=(.25-.75*.025)/(.75*1.025);h['liq']=h.sh>L;R['mark_liq_days']=int(h.liq.sum());R['mark_liq_book_days']=int(h[h.liq].date.nunique());R['held_pair_days']=len(h);R['mark_doubled']=int((h.sh>1).sum());R['worst_coin_rise']=float(h.sh.max())
e=pd.Series(np.where(h.liq,h.w*(.75*h.rs-.25)-h.basis,0),h.date).groupby(level=0).sum().reindex(r2.index).fillna(0);R['fixed_no_topup']=J(r2+e);R['fixed_no_topup_all_costs']=J(rr+e);R['fixed_no_topup_cost2']=J(rr2+e)
ln=(h.w*.75*h.sh).groupby(h.date).sum()/(h.w*.25).groupby(h.date).sum();R['shared_margin_worst_use']=float(ln.max());print((r2+e)['2020':].nsmallest(5).round(4));print(ln.nlargest(4).round(2))
X=(r2-t0);R['failure']={f'{int(100*s)}pct_on_one_exchange':dict(day_loss=100*s,years_of_extra_since2022=round(s*100/R['hole_and_stamp_fixed']['extra_2022_2025'],1),years_all=round(s*100/R['hole_and_stamp_fixed']['extra_2020_2025'],1),in_40pct_sleeve=40*s) for s in (.2,.5,1.)}
json.dump(R,open('fix.json','w'),default=float,indent=1);[print(k,v if not isinstance(v,dict) else {a:(float(z) if not isinstance(z,dict) else {k:float(u) if not isinstance(u,dict) else u for k,u in z.items()}) for a,z in v.items()}) for k,v in R.items()]
pd.DataFrame(dict(theirs=r0,fixed=r2,fixed_cost=rr,notop=rr+e,t=t0)).to_pickle('inc_fixed.pkl')
