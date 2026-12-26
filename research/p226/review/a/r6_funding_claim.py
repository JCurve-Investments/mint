from own import *
M=mint(); LOW=.3541951600275804; S0="2020-07-01"; T=tb()
f=pd.read_parquet(f"{RAW}/income/funding.parquet"); f=f[f.s=="BTCUSDT"]; u=pd.to_datetime(f.t,unit="s"); A=f.groupby(u.dt.normalize()).f.sum()
used=((M.carry+.01/365)/.75/LOW); a=used*365; first=a[(a-.08).abs()>1e-6].index[0]; print("funding inside MINT's saved carry part is an assumed 8% until",first.date(),"; equals Binance after:",float((used-A)[first:"2025-06-29"].abs().max()))
A=A.reindex(M.index); print("true funding 2020-07 to that day %.1f%%/yr"%(36500*A[S0:first].mean()),"after %.1f%%"%(36500*A[first:].mean())); ok=M.index[(M.index>=S0)&(M.index<="2025-06-29")]
b=M.best[ok]; h=M.hb[ok]; F=A[ok]
def acc(fl,fc,x=0): return b+.5*h*(.03/365-fl)+.5*((.75*fc-.01/365)-M.carry[ok])
show("team: trend at true x safety, carry left as stored",b,b+.5*h*(.03/365-F*LOW))
show("BOTH at true x safety (.354)",b,acc(F*LOW,F*LOW)); show("carry alone moved to true x safety",b,acc(.03/365,F*LOW))
k=.03/(36500*F.mean()/100); print("safety factor that really averages 3%:",round(k,3)); show("both at true funding cut to a 3% average",b,acc(F*k,F*k))
show("both at funding fully paid",b,acc(F,F))
show("after the switch date only: trend at true x safety",b[first:],(b+.5*h*(.03/365-F*LOW))[first:]); show("after the switch date only: both paid in full",b[first:],acc(F,F)[first:])
# since 2015: before Binance funding exists nothing can be checked
d=(.5*h*(.03/365-F*LOW)); print("team's difference by year",(100*d.groupby(d.index.year).sum()).round(2).to_dict()); d=acc(F*LOW,F*LOW)-b; print("consistent difference by year",(100*d.groupby(d.index.year).sum()).round(2).to_dict())
# FUNDING-PARK by year without best year, T-bill credit on .75 only, baseline carry on true funding
import importlib.util
