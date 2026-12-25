"""Cheap gaps: measures missing in the frontier table; value of compounding; how many cells of the ability map are filled."""
import sys,os,re; os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/refine/final/code')
from lib import *
OA='/home/user/mint/research/refine/audit/out/'; t=TBl[A:Z]; tr=(M2F-TBl)[A:Z]; cr=(KC-.1*TB)[A:Z]; cr=(cr-cr.mean()+.5/36500)/.10; rs=xR[A:Z]; rs=rs-rs.mean()+.5/36500; F=pd.read_csv(R0+'final/out/frontier_final.csv'); rows=[]
for kind,cols in(('planned mix',None),('best past mix','best_past_mix')):
    for _,f in F.iterrows():
        if cols is None: a,c,r=f.trend,f.crash,f.reserve
        else:
            q=dict((k,float(v)/100) for v,k in re.findall(r'(-?[\d.]+)% (trend|crash|reserve)',f[cols])); a,c,r=q.get('trend',0),q.get('crash',0),q.get('reserve',0)
        x=t+a*tr+c*cr+r*rs; m=metrics(x,t); y=(1+x).groupby(x.index.year).prod()-1; rows.append(dict(target=f.target_fall,kind=kind,trend=a,crash=c,reserve=r,past_return=m['cagr'],past_fall=m['maxdd'],swing=m['vol'],sharpe=m['sharpe_over_cash'],sortino=m['sortino'],shortfall_5pct_day=m['es5_day'],shortfall_5pct_month=m['es5_month'],worst_day=m['worst_day'],worst_month=m['worst_month'],worst_year=100*y.min(),longest_wait_days=m['longest_underwater_days'],return_per_fall=m['calmar']))
Q=pd.DataFrame(rows); Q.to_csv(OA+'frontier_measures.csv',index=False,float_format='%.2f'); print(Q.round(2).to_string())
W=[]
for n in S:
    x=S[n][A:Z]; full_=float((1+x).prod()); fixed=1+float((x-t).sum()); yr=1.; safe_=0.
    for y,z in x.groupby(x.index.year): g=float((1+z).prod())-1; safe_=safe_*float((1+t[z.index]).prod())+max(g,0); yr=yr+min(g,0) if g<0 else yr
    W.append(dict(candidate=n,all_reinvested=full_,fixed_stake_excess_only=fixed,gains_swept_to_tbills_each_year=yr+safe_,a_year_reinvested=100*(full_**(365/len(x))-1),a_year_swept=100*((yr+safe_)**(365/len(x))-1)))
W=pd.DataFrame(W); W.to_csv(OA+'compounding.csv',index=False,float_format='%.3f'); print(W.round(2).to_string())
m=pd.read_csv(R0+'intel/out/ability_map.csv'); c=['forecast_gain','money_before_costs','money_after_costs','risk_change','profit_given_up','net_effect_on_whole_portfolio']; print(len(m),'pairs; filled:',m[c].notna().sum().to_dict(),'all six:',int(m[c].notna().all(axis=1).sum()),'uses',m.use.nunique())
