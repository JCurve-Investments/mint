"""Day by day: the same 10% of the account waits behind thin pairs, and moves to the crash orders (base or form C) while the crash gate is open. Links with MINT."""
import json,sys; from sim import *
from confirm import TB
MI=pd.read_csv("/home/user/w/r/research/grand3/portfolio/out/daily.csv",index_col=0,parse_dates=True); cr=pd.read_csv("/home/user/w/r/research/grand3/crash/out/daily_cd.csv",index_col=0,parse_dates=True)
O={}
def stat(x): c=(1+x).cumprod(); return dict(ret=round(100*float(c.iloc[-1]**(365.25/len(x))-1),2),fall=round(100*float((c/c.cummax()-1).min()),2),sharpe=round(float(x.mean()/x.std()*365.25**.5),2))
for tag in sys.argv[1:]:
    z=pd.read_parquet(f"{D}fills_{tag}.parquet"); I=pd.read_csv(f"../out/months_{tag}.csv",index_col=0); use=I.index[I.pairs>=20]; ix=pd.DatetimeIndex(np.concatenate([pd.date_range(m+"-02",pd.Timestamp(m+"-01")+pd.offsets.MonthEnd(0)).values for m in use])); z=z[z.m.isin(use)]; z["date"]=pd.to_datetime(z.t//86400*86400,unit="s"); yr=len(ix)/365.25; tb=pd.Series([TB[m] for m in ix.strftime("%Y-%m")],ix)/100/30.4*.1; P={}
    for acct,N in ((10000,20),(25000,20),(100000,20),(100000,40)):
        W=.1*acct; day=lambda q:(np.minimum(W/N,.5*q.under)*q.net/100*q[f"top{N}"]).groupby(q.date).sum().reindex(ix).fillna(0)/acct
        thin=day(z); shut=day(z[~z.gate]); r=dict(thin_points_a_year=100*thin.sum()/yr,thin_when_gate_shut=100*shut.sum()/yr,interest_lost=100*tb.sum()/yr,worst_day=100*thin.min(),worst_month=100*thin.groupby(ix.strftime("%Y-%m")).sum().min(),share_from_best_5_days=float(thin.nlargest(5).sum()/thin.sum()),link_day=float(thin.corr(MI.MINT.reindex(ix))),link_month=float(thin.groupby(ix.strftime("%Y-%m")).sum().corr(MI.MINT.reindex(ix).groupby(ix.strftime("%Y-%m")).sum())))
        for q in (.3,.5,.7): zz=z.assign(net=np.where(z.net>0,z.net*(1-q),z.net)); r[f"{int(100*q)}% of winners missed"]=100*day(zz).sum()/yr
        r["double cost"]=100*day(z.assign(net=z.net-.4)).sum()/yr
        for c in ("c_base","c_C"):
            k=cr[c].reindex(ix).fillna(0); k=k/(100 if k.abs().max()>1 else 1); r[c+" alone"]=100*k.sum()/yr; r[c+" + thin, one pot, money moves to crash orders while the gate is open"]=100*(k+shut).sum()/yr; r[c+" worst day of both"]=100*(k+shut).min(); r[c+" link daily"]=float(k.corr(shut)); r[c+" two pots (20% waiting)"]=100*(k+thin).sum()/yr
        m=MI.MINT.reindex(ix); r["MINT"]=stat(m); r["MINT + thin (half effect, less interest)"]=stat(m+.5*thin-tb); k=cr.c_C.reindex(ix).fillna(0); r["MINT + thin + C, one pot, half effect, less interest"]=stat(m+.5*(shut+k)-tb)
        P[f"${acct}, {N} orders"]={k:(round(v,3) if isinstance(v,(float,np.floating)) else v) for k,v in r.items()}
    O[tag]=P
json.dump(O,open("../out/share.json","w"),indent=1,default=float); print(json.dumps(O,indent=1,default=float))
