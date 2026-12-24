"""One rule for all. Separate books are judged at their best size (reward beyond what the link with MINT explains): a=(points at 20% size + .51)/2.75, prior PRIOR_SR, limit .163 (= +.10 point at best size), as teams learn and slow did; changes of MINT's own rule in points.
Settling: new evidence with its own error sn that is independent of what we have; the spread between markets is never shrunk."""
import json,glob,sys; sys.path.insert(0,"/home/user/mint/research/final109"); import status as S; import numpy as np; from scipy import stats
H="/home/user/mint/research/final109/teams"; D={}
for f in glob.glob(f"{H}/*/entries/*.json"): d=json.load(open(f)); d["team"]=f.split("/")[-3]; D[d["code"]]=d
def st(e,s,sn,prior,tiny,n=60000):
    m,q,_=S.shrink(e,s,prior); z=np.random.default_rng(109).normal(size=(2,n)); t=m+q*z[0]; x=t+sn*z[1]; w=1/s**2,1/sn**2; p=(w[0]*e+w[1]*x)/sum(w); sa=sum(w)**-.5; k=prior[1]**2/(prior[1]**2+sa**2); pm=prior[0]+k*(p-prior[0]); c=stats.norm.cdf(pm/(np.sqrt(k)*sa)); y=c>=.95; no=~y&((c<=.05)|(p+1.645*sa<=tiny)); return round(float(y.mean()),2),round(float(no.mean()),2)
BOOK=set("BYAKUGAN DIR-H3 FG-BTCFLOW LIQUIDATION MI1-CAUSE-GOLDVOL MI1-D6 OPT-DIR POKER-BTC S1-STATE VIX-ROLL VO-SELL MI1-LEAD-FALLS MI1-LEAD-5SIGMA JUMPS C5-NEWS FOLLOW-R4 GATES HEADLINE-BALANCE NEWS-AI READER-R2 NEWS-RULES STALE-NEWS S6-H7 WORD-MODEL MI1-D5 HYBD-PREM S5-KALSHI ANT-TRADE MATCHED-YEARTREND COIN-DIPS TECH-ACCOUNT Q5-FROG Q3-VALUE".split())
print("ALL separate books of teams deriv, news, rules at best size")
for c in sorted(BOOK):
    d=D[c]; e,s=d["est"],d["se"]; a,q=(e+.51)/2.75,s/2.75; ch=S.shrink(a,q,S.PRIOR_SR)[2]; up=a+1.645*q; r="rejected" if ch<=.05 or up<=.163 else "open"; print(f"{c:18s} {d['status']:10s} reward beyond MINT {a:+.2f} ({q:.2f}) upper {up:+.2f} chance {ch:.3f} (points rule {S.shrink(e,s)[2]:.3f}) -> {r}")
if __name__=="__main__": pass
