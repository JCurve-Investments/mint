"""Devil B: bond carry from raw yields, four classic factors with own cost assumptions, multi-style funds."""
import json, os, glob, numpy as np, pandas as pd
from scipy import stats as st
HERE=os.path.dirname(os.path.abspath(__file__)); R="/tmp/e8/raw"; P=f"{R}/fund1_pros"; END=pd.Timestamp("2025-07-01"); O={}
def sr(x,ppy=12,L=6,B=3000,seed=19):
    x=np.asarray(x.dropna(),float); n=len(x); k=int(np.ceil(n/L)); g=np.random.default_rng(seed); i=(g.integers(0,n,(B,k))[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n]%n; y=x[i]; s=y.mean(1)/y.std(1)*ppy**.5; v=x.mean()/x.std()*ppy**.5; return dict(sr=round(float(v),3),se=round(float(s.std()),3),p=round(float(st.norm.sf(v/s.std())),4),n=n)
def show(k,v): O[k]=v; print(k,v)
# --- C4
def rd(p):
    d=pd.read_csv(p); s=pd.Series(pd.to_numeric(d.iloc[:,1],errors="coerce").values,pd.PeriodIndex(pd.to_datetime(d.iloc[:,0]),freq="M")); return s[s.index<pd.Period("2025-07")]/100
CC=sorted(os.path.basename(f)[8:-4] for f in glob.glob(f"{P}/fred/IRLTLT01*.csv")); Y=pd.DataFrame({c:rd(f"{P}/fred/IRLTLT01{c}.csv") for c in CC}).sort_index(); S=pd.DataFrame({c:rd(f"{P}/fred/IR3TIB01{c}.csv") for c in CC}).reindex(Y.index)
def price(c,y,n): # annual-coupon bond, fractional life
    k=np.arange(1,11); t=k-(10-n); return sum(c*(1+y)**(-ti) for ti in t)+(1+y)**(-n)
y0=Y.shift(1); r=price(y0,Y,10-1/12)-1-S.shift(1)/12          # full price: the coupon that builds up is inside
def carry(cols=CC,cost=.0004,rolls=4,skip=1,mn=8,start=None):
    r_,sg=r[cols],(Y-S)[cols].shift(1+skip); v=r_.rolling(36,min_periods=24).std().shift(1); ok=sg.notna()&v.notna()&r_.notna(); k=sg.where(ok).rank(axis=1); k=k.sub(k.mean(axis=1),axis=0); w=k/v; w=w.where(ok.sum(axis=1)>=mn).dropna(how="all").fillna(0); w=w.div(w.abs().sum(axis=1),axis=0)*2; g=(w*r_.reindex(w.index).fillna(0)).sum(axis=1); c=cost*(w.diff().abs().sum(axis=1)+w.abs().sum(axis=1)*2*rolls/12); return g,g-c,g-2*c
g,n,n2=carry(); show("C4",dict(first=str(n.index[0]),countries=len(CC),gross=sr(g),net=sr(n),doubled=sr(n2),to_2004=sr(n[:"2004"]),since_2005=sr(n["2005":]),since_2015=sr(n["2015":])))
FUT="AU CA DE ES FR GB IT JP US".split(); q=carry(FUT,mn=5)[1]; show("C4 nine countries with a liquid bond future",dict(all=sr(q),since_2005=sr(q["2005":])))
for nm,a in {"two months skipped":dict(skip=2),"no euro repeat: DE only":dict(cols=[c for c in CC if c not in "FR NL BE AT FI ES IT IE PT".split()],mn=6),"without ZA":dict(cols=[c for c in CC if c!="ZA"]),"without KR ZA NZ PT IE":dict(cols=[c for c in CC if c not in "KR ZA NZ PT IE".split()])}.items(): q=carry(**a)[1]; show("C4 "+nm,dict(all=sr(q),since_2005=sr(q["2005":])))
bad=(n["1976":"1985"]).nlargest(5); print("best early months",bad.round(3).to_dict()); x=n.copy(); w5=x.nlargest(6).index; O["C4 without best 6 months"]=sr(x.drop(w5)); print("without best six months",O["C4 without best 6 months"])
# --- C1
C="usa gbr deu fra jpn aus can che swe dnk nor fin esp ita nld bel hkg sgp".split(); TH=["value","momentum","quality","low_risk"]
d=pd.read_parquet(f"{P}/jkp/themes_m.parquet"); d=d[d.location.isin(C)&d.name.isin(TH)]; assert d.date.max()<END; X=d.assign(m=d.date.dt.to_period("M")).pivot_table(index="m",columns=["location","name"],values="ret",observed=True); k=pd.read_parquet(f"{P}/jkp/mkt_m.parquet"); k=k[k.location.isin(C)]; K=k.assign(m=k.date.dt.to_period("M")).pivot_table(index="m",columns="location",values="ret",observed=True).reindex(X.index)
H={}
for c in C:
    for t in TH: z=X[c,t]; be=(z.rolling(36,min_periods=24).cov(K[c])/K[c].rolling(36,min_periods=24).var()).shift(1); H[c,t]=z-be*K[c]
H=pd.DataFrame(H); V=H.rolling(36,min_periods=24).std().shift(1)
def c1(turn,side,fixed,net=1.,cs=C,th=TH,tax=True):
    TX=dict(gbr=.0025,fra=.0015,ita=.0005,esp=.001,hkg=.001,che=.00075); o={}
    for c in cs: o[c]=pd.DataFrame({t:(H[c,t]-net*(turn[t]*(side+(TX.get(c,0) if tax else 0))+fixed)/12)/V[c,t] for t in th}).mean(axis=1)
    return pd.DataFrame(o).mean(axis=1).dropna()
T0=dict(value=3.5,momentum=10.2,quality=3.5,low_risk=5)
show("C1",dict(gross=[sr(c1(T0,0,0,tax=False)[a:]) for a in("2005","2015")],net_their_assumption=[sr(c1(T0,.001,.01875)[a:]) for a in("2005","2015")]))
def r2(**a): z=c1(**a); return [(lambda q:(q["sr"],q["se"]))(sr(z[s:])) for s in("2005","2015")]
CASES={"trades only, no fixed charge":dict(turn=T0,side=.001,fixed=0),"fixed charge only":dict(turn=T0,side=0,fixed=.01875,tax=False),"my case: one merged book per country, 40% cancels, .05% a side + purchase tax, .5% lending, dividend tax, .5% financing":dict(turn=T0,side=.0005,fixed=.01375,net=.6),"merged, their unit costs, 40% cancels":dict(turn=T0,side=.001,fixed=.01875,net=.6),"slower: value, quality, low risk at 2 a year":dict(turn=dict(value=2,quality=2,low_risk=2),side=.001,fixed=.01875,th=["value","quality","low_risk"]),"US only, their costs":dict(turn=T0,side=.001,fixed=.01875,cs=["usa"]),"US only, merged, my unit costs":dict(turn=T0,side=.0005,fixed=.01375,net=.6,cs=["usa"]),"turnover 50% higher than theirs":dict(turn={a:1.5*b for a,b in T0.items()},side=.001,fixed=.01875)}
for nm,a in CASES.items(): show("C1 "+nm,r2(**a))
be={}
for s in("2005","2015"):
    l,h=0.,5.
    for _ in range(40):
        m_=(l+h)/2; l,h=(m_,h) if c1(T0,.001,.01875,net=m_)[s:].mean()>0 else (l,m_)
    be[s]=round(l,2)
show("C1 break-even share of their costs",be)
# long-only: own test with long-only funds against the index they follow is in the team's E3. Here the arithmetic: a long-only tilt keeps about half of the two-sided return and pays no lending
# --- multi-style funds
import sys; sys.path.insert(0,"/home/user/mint/research/p226"); import bench as b
def px(t): s=pd.read_parquet(f"{P}/y/{t}.parquet").adj; assert s.index.max()<END; return s
rf=pd.read_csv(f"{R}/t3/dtb3.csv"); rf=pd.Series(pd.to_numeric(rf.iloc[:,1],errors="coerce").values,pd.to_datetime(rf.iloc[:,0])).ffill()/100; spx=px("SPY"); ix=spx.index; RF=rf[rf.index<END].reindex(ix,method="ffill").shift(1)*ix.to_series().diff().dt.days/365; spr=(spx.pct_change()-RF).dropna()
Fd="QSPIX QMNIX QLEIX BTAL ADAIX QAI".split(); Z=pd.DataFrame({t:(px(t).reindex(ix).pct_change(fill_method=None).clip(-.2,.2)-RF) for t in Fd if os.path.exists(f"{P}/y/{t}.parquet")})
hd=pd.DataFrame({t:Z[t]-(Z[t].rolling(252,min_periods=120).cov(spr)/spr.rolling(252,min_periods=120).var()).shift(2)*spr for t in Z})
def grp(Z,share=.2):
    w=(1/Z.rolling(120,min_periods=60).std().shift(2)).where(Z.notna()); w=w.div(w.sum(axis=1),axis=0); s=(w*Z).sum(axis=1)[w.sum(axis=1)>0]; a,mny=b.add_stream(s.reindex(pd.date_range(s.index[0],"2025-06-30")).fillna(0),share); g_=b.gain(b.mint().best.reindex(a.index),a); q=sr(s,252,126); return dict(first=str(s.index[0])[:10],sr=q["sr"],se=q["se"],since2015=sr(s["2015":],252,126)["sr"],gain=round(g_["gain"],2),gain_se=round(g_["se"],2),p=round(g_["p"],3),money=round(mny,2))
show("funds unhedged",grp(Z)); show("funds hedged",grp(hd)); show("funds hedged, without the AQR three",grp(hd[[c for c in hd if c[0]!="Q" or c=="QAI"]])); show("funds hedged, AQR only",grp(hd[[c for c in("QSPIX","QMNIX","QLEIX") if c in hd]]))
# --- overlooked candidate (exploratory, known history): plain share and bond ownership
sp=spr; tl=(px("IEF").reindex(ix).pct_change(fill_method=None)-RF); on=(spx.rolling(50).mean()>spx.rolling(200).mean()).shift(1).fillna(False).astype(float); cal=lambda s: s.reindex(pd.date_range(s.index[0],"2025-06-30")).fillna(0)
ew=pd.DataFrame({t:px(t).reindex(ix).pct_change(fill_method=None)-RF for t in ("SPY","EFA","EEM")}).dropna().mean(axis=1); rp=(sp/sp.rolling(120).std().shift(2)+tl/tl.rolling(120).std().shift(2)).dropna()/200
for nm,s in {"US shares held":sp,"US shares, 50/200 trend":sp*on-on.diff().abs()*.0005,"world shares held":ew,"shares and bonds, equal risk":rp}.items():
    s=s.dropna(); O["own "+nm]={}
    for sh in (.2,.4): a,mny=b.add_stream(cal(s),sh); m_=b.mint().best.reindex(a.index); g_=b.gain(m_,a); O["own "+nm][str(sh)]=dict(gain=round(g_["gain"],2),se=round(g_["se"],2),p=round(g_["p"],3),money=round(mny,2),link=round(float(np.corrcoef(cal(s).reindex(m_.index).fillna(0),m_)[0,1]),2),fall=[round(100*b.drawdown(m_),1),round(100*b.drawdown(a),1)])
    O["own "+nm]["sharpe_all_history"]=sr(s,252,126); O["own "+nm]["to_2015"]=sr(s[:"2015-07"],252,126)["sr"]; O["own "+nm]["since_2015_08"]=sr(s["2015-08":],252,126)["sr"]; print(nm,O["own "+nm])
json.dump(O,open(f"/tmp/work/devil_b/part_pros.json","w"),indent=1)
