"""Main columns of final/out/candidates.csv from candidates_daily.csv. Own code, no team module."""
import pandas as pd,numpy as np,json
F='/home/user/mint/research/refine/final/out/'; O='/home/user/mint/research/refine/audit/out/'
D=pd.read_csv(F+'candidates_daily.csv',index_col=0,parse_dates=True); C=pd.read_csv(F+'candidates.csv',index_col=0); assert D.index.max()<pd.Timestamp('2025-07-01') and D.notna().all().all() and (D.index.to_series().diff().dropna()==pd.Timedelta('1D')).all()
t=D['T-bills']; n=len(D); rows=[]
def tax(r):
    m=1.;loss=0.
    for y in sorted(set(r.index.year)): z=(1+r[r.index.year==y]).prod(); g=m*(z-1); b=max(g-loss,0); loss=max(loss-g,0); m=m*z-.3*b
    return 100*(m**(365/n)-1)
for k in C.index:
    r=D[k]; e=(1+r).cumprod(); x=r-t; pk=e.cummax().clip(lower=1); u=(e/pk<1).values; run=best=0
    for q in u: run=run+1 if q else 0; best=max(best,run)
    mth=(1+r).groupby([r.index.year,r.index.month]).prod()-1; z=dict(net=100*(e.iloc[-1]**(365/n)-1),fall_at_closes=100*(1-e/pk).max(),sharpe=x.mean()/x.std(ddof=0)*365**.5,sortino=x.mean()*365**.5/np.sqrt((np.minimum(x,0)**2).mean()),swing=100*r.std(ddof=0)*365**.5,worst_day=-100*r.min(),worst_month=-100*mth.min(),longest_recovery_days=best,after_tax_30_net_gain=tax(r),since_2022=100*((1+r['2022':]).prod()**(365/len(r['2022':]))-1))
    for y in range(2020,2026): z[str(y)]=100*((1+r[str(y)]).prod()-1)
    for a,v in z.items(): rows.append(dict(candidate=k,column=a,final=C.loc[k,a],mine=round(v,3),gap=round(v-C.loc[k,a],3)))
Q=pd.DataFrame(rows); Q.to_csv(O+'candidates_check.csv',index=False); print(Q.groupby('column').gap.apply(lambda s:s.abs().max())); print(len(Q),'cells; over .011:',Q[Q.gap.abs()>.011].to_string())
# consistency of tax and planning columns
W={'Original Best MINT':(1,0,0,0,0),'Refined Best MINT':(1,.5,0,0,0),'Original CORE':(.6,0,.5,.2,.1),'Refined CORE':(.6,.3,.5,.2,.1),'Original GROWTH':(.9,0,.5,0,0),'Refined GROWTH':(.9,.45,.5,0,0),'Full trend + crash orders':(1,.5,.5,0,0),'Refined CORE, no insurance fund':(.6,.3,.5,.2,0),'60% refined MINT + 200-day':(.6,.3,0,0,0)}
bill=100*((1+t).prod()**(365/n)-1); J={'T-bills a year':bill}; bad=[]
for k,(w,s,c,re,ins) in W.items():
    c_=C.loc[k]; simple=w*14+(1-w)*bill+s+c+re*.5+ins*3; J[k]=dict(simple_plan=round(simple,2),plan=c_.plan_return,gross_less_cost_less_net=round(c_.gross-c_.costs-c_.net,2),gap30=round(30-c_.plan_return-c_.gap_to_30_return,2),gap1=round(c_.plan_fall_5y-1-c_.gap_to_1_fall,2),tax_share_past=round(1-c_.after_tax_30_net_gain/c_.net,3),tax_share_plan=round(1-c_.plan_after_tax_30_net_gain/c_.plan_return,3))
    for nm,ok in(('net tax above 30%',c_.after_tax_30_net_gain>=.69*c_.net),('win tax lighter than net tax',c_.after_tax_30_every_win<=c_.after_tax_30_net_gain),('plan taxes ordered',c_.plan_after_tax_30_every_win<=c_.plan_after_tax_30_net_gain<=c_.plan_return),('10y fall above 5y',c_.plan_fall_10y>=c_.plan_fall_5y),('range holds middle',c_.plan_low<c_.plan_return<c_.plan_high and c_.plan_fall_5y_low<c_.plan_fall_5y<c_.plan_fall_5y_high),('inside day above closes',c_.fall_inside_day>=c_.fall_at_closes)):
        if not ok: bad.append((k,nm))
J['failed ordering tests']=bad; json.dump(J,open(O+'plan_tax_check.json','w'),indent=1); print(json.dumps(J,indent=0))
