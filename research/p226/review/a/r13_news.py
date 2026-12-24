"""NEWS-BURST own build. Headlines are only counted here, nothing is printed or saved."""
import warnings; warnings.filterwarnings("ignore")
from own import *
import re,ast
N="/mnt/project-files/news_test"; L=[pd.read_parquet(f"{N}/{f}.parquet")[["t","title","source"]] for f in("news_cd","news_cd_part2")]
for f in glob.glob("/tmp/work/news/cd/*.json")+glob.glob("/tmp/e8/raw/news/cd/*.json"): L.append(pd.DataFrame(json.load(open(f)),columns=["t","title","source"]))
h=pd.concat([x.assign(t=pd.to_datetime(x.t,utc=True,format="mixed").dt.tz_localize(None)) for x in L]); h=h[(h.t>="2019-11-01")&(h.t<END)].dropna(subset=["title"]); h["title"]=h.title.astype(str).str.strip(); h=h.drop_duplicates(["t","title","source"]); print("headlines",len(h),"last",h.t.max())
src=open("/home/user/wt/e8/research/intel1/causes.py").read(); O=ast.literal_eval(re.search(r"^OTH = (\{.*?\})$",src,re.M).group(1)); W=dict(ETH=r"ethereum|\beth\b",XRP=r"ripple|\bxrp\b",SOL=r"solana|\bsol\b",BNB=r"binance coin|\bbnb\b",DOGE="doge",ADA=r"cardano|\bada\b",LTC=r"litecoin|\bltc\b",LINK="chainlink")|O
C=pd.read_parquet(f"{RAW}/income/coins.parquet"); C["date"]=pd.to_datetime(C.date); C=C.drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c").asfreq("D"); R=C.pct_change(fill_method=None).clip(-.9,3); day=h.t.dt.normalize(); low=h.title.str.lower(); last=h.t.max().normalize()
def run(lag=1,cm=1.,shift_news=0,side=0,funding=0.,upto=None):
    H=pd.DataFrame(0.,C.index,[s+"USDT" for s in W if s+"USDT" in C]); n=0
    for s,p in W.items():
        k=s+"USDT"
        if k not in C: continue
        c=C[k]["2019-11-01":]; c=c[c.first_valid_index():c.last_valid_index()] if c.notna().any() else c; r=c.pct_change(fill_method=None); sd=np.sqrt((r**2).ewm(alpha=.06,min_periods=30).mean()-r.ewm(alpha=.06,min_periods=30).mean()**2).shift(1); m=NEWS[s].shift(shift_news).reindex(c.index).fillna(0); q=m.shift(1); z=(m-q.rolling(60,min_periods=30).mean())/q.rolling(60,min_periods=30).std(); e=(r.abs()/sd>1)&(z>1)&(m>0)&(c.index>="2020-01-01")&(c.index<=last-6*D); g=np.sign(r)*np.minimum(.5,.10/365**.5/sd)/5**.5
        if side: e&=np.sign(r)==side
        w=(g.where(e,0.)).fillna(0); n+=int(e.sum()); H[k]=sum(w.shift(lag+j).fillna(0) for j in range(5)).reindex(C.index).fillna(0)
    H=H.div(H.abs().sum(axis=1).clip(lower=1),axis=0); B=-H.sum(axis=1); ret=(H*R[H.columns].fillna(0)).sum(axis=1)+B*R.BTCUSDT.fillna(0)-(H.diff().abs().sum(axis=1)*.0015+B.diff().abs()*.001)*cm; return ret["2020-01-01":last],n,H
NEWS={s:np.log1p(day[low.str.contains(p)].value_counts()).reindex(pd.date_range("2019-11-01",last)).fillna(0) for s,p in W.items()}
for lab,kw in (("plain",{}),("doubled cost",dict(cm=2.)),("late",dict(lag=2)),("headline count one day older",dict(shift_news=1)),("falls only",dict(side=-1)),("rises only",dict(side=1))):
    s,n,H=run(**kw); m,a,w=stream(s); i=m.index<=last; show(f"NEWS-BURST {lab} (events {n})",m[i],a[i]); 
    if lab=="plain": d=(a-m)[i]; print("   from 2024: %+.2f"%eq(m[i]["2024":],a[i]["2024":]),"coins",int((H!=0).any().sum()),"first price of each coin after 2020:",sum(C[k].first_valid_index()>pd.Timestamp("2020-01-01") for k in H))
