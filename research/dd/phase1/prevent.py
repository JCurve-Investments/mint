"""Phase 1b: for each loss cause, the loss a perfect hindsight cut would save, and what the plainest real-time rule saves and costs. Descriptive, not a test of a proposal."""
import sys; sys.path.insert(0,"/home/user/mint/research/dd"); from dd import *
M=real(); m=mint(M); c=rf(M); b=account(M,m); B=pd.read_parquet(f"{RAW}/dd/split.parquet")[START:]; J=json.load(open(HERE+"/phase1/episodes.json")); D=np.zeros(len(b),bool)
for e in J["episodes"]: D|=(b.index>=e["start"])&(b.index<=e["bottom"])
p6=M.p6[:-1]; sig=btc_sig(M); size=np.minimum(.4/(btc_vol(M)*365**.5),1); 
def age(s):
    a=np.zeros(len(s))
    for h in range(4):
        x=s[h::4]; k=0; o=[]
        for v in x: k=k+1 if v>0 else 0; o.append(k)
        a[h::4]=o
    return a
A=age(sig); z=np.zeros(len(p6)); z[4:]=(p6[4:]/p6[:-4]-1)/np.nan_to_num(btc_vol(M),nan=.04)[4:]
hi=pd.Series(p6).rolling(120,min_periods=1).max().values; v=np.nan_to_num(btc_vol(M),nan=.04)
def hold(want,n):  # condition persists n days
    s=pd.Series(want.astype(float)).rolling(4*n,min_periods=1).max().values; return s
g=gold_hold(M)
R={ "Bitcoin false starts: wait 10 days before buying":dict(wb=btc_hold(M,sig=sig*(A>10)),wg=g),
 "Winners giving back: leave 3 normal days below the 30-day high":dict(wb=btc_hold(M,sig=sig*(p6>hi*(1-3*v))),wg=g),
 "Sudden shocks: out for 5 days after a fall of 2.5 normal days":dict(wb=btc_hold(M,sig=sig*(1-hold(z<-2.5,5))),wg=g),
 "Both assets together: half of each when both are held":None,
 "Large holdings: never above half":dict(wb=btc_hold(M,cap=.5),wg=gold_hold(M,cap=.5)),
 "Costs: free trading (not possible, shows the ceiling)":"free"}
both=(np.repeat(np.r_[0,g[:-1]]>0,4)&(m["wb"]>0)); w=m["wb"]*np.where(both,.5,1); gg=g*np.where(both[3::4],.5,1); R["Both assets together: half of each when both are held"]=dict(wb=w,wg=gg)
O={}
for k,d in R.items():
    n=account(M,m,mult=0) if d=="free" else account(M,d); x=(n-b)*100; yr=len(b)/365; f=fair(n,b,c,B=500)
    O[k]=dict(saved_in_falls=float(x[D].sum()),lost_elsewhere=float(x[~D].sum()),net_a_year=float(x.sum()/yr),fall=100*float(mdd(n)),cagr=100*float(cagr(n)),rpf_gain=f["rpf_gain"],p=f["p"]); print(k,clean(O[k]))
json.dump(clean(O),open(HERE+"/phase1/prevent.json","w"),indent=1)
print("share of days in falls",D.mean(), "return in falls",100*b[D].sum(),"outside",100*b[~D].sum())
# exposures and simple tags
P=pd.read_parquet(f"{RAW}/dd/parts.parquet")[START:]; both=(P.btc<0)&(P.gold<0); sh=(P.rb/pd.Series(np.nan_to_num(btc_vol(M),nan=.04)[::4],M.days)[START:])<-2.5
print("in falls: both-down days",100*(P.btc+P.gold)[both&D].sum(),"shock days",100*P.btc[sh&D].sum(),"corr in falls",P.btc[D].corr(P.gold[D]),"outside",P.btc[~D].corr(P.gold[~D]))
