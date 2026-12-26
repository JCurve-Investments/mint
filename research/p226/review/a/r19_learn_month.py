"""TM-LEARN with gold traded by session, and BRK-MONTH with a financing charge on Bitcoin. Needs r16_learn.py to have run."""
import warnings; warnings.filterwarnings("ignore")
src=open("/home/user/mint/research/p226/review/a/r16_learn.py").read(); src="from own import *\n"+src[src.index('W=pd.read_pickle'):src.index('for lab,kw in (("plain"')]; exec(src)
def leg(k,sess):
    w=band(W["gold",k]); g=gr[gr.index>=w.index[0]]; w=w.reindex(pd.date_range(w.index[0],END-D)).ffill(limit=6).fillna(0)
    if sess: h=w.reindex(g.index).shift(2).fillna(0)          # value at the end of session i, filled at the close of i+1, earns i+2
    else: h=w.shift(2).reindex(g.index).fillna(0)
    x=h*g.fillna(0)-h.diff().abs().fillna(0)*.0005; return x.reindex(pd.date_range(g.index[0],END-D)).fillna(0)
def tot(k,sess):
    a=band(W["btc",k]); a=a.reindex(pd.date_range(a.index[0],END-D)).ffill(limit=6).fillna(0); h=a.shift(1).fillna(0); r=P.btc.reindex(h.index).fillna(0); L=[h*r-h.diff().abs().fillna(0)*.001,leg(k,sess)]; return pd.concat([(x*(.1/365**.5/x.rolling(365,min_periods=90).std().shift(2)).clip(upper=5)).fillna(0) for x in L],axis=1).mean(axis=1)["2005-04-04":]
for s in (False,True): m,n,w=stream(tot("w_l",s)); show(f"TM-LEARN gold by session={s}",m,n)
Q=mint(); s=pd.read_parquet(f"{RAW}/p226/PLANNER-GOLD.parquet").r.dropna(); d=(s-Q.best).dropna(); print("PLANNER-GOLD off-gold days biggest",float(d[Q.gold.abs()<1e-9].abs().max()),json.load(open(glob.glob(f"{P226}/teams/mind/entries/PLANNER-GOLD.json")[0]))["test"][:300])
gz=Q.gold.abs()>1e-4; q=(1+d/(.5*Q.gold)).where(gz).clip(0,3).ffill().fillna(1); q2=q.copy(); t=np.flatnonzero(Q.index.dayofweek==1); t=t[t>3]; q2.iloc[t]=q.iloc[t-3].values; print("PLANNER-GOLD as is %.2f, Monday sessions one decision older %.2f"%(eq(Q.best,Q.best+.5*Q.gold*(q-1)),eq(Q.best,Q.best+.5*Q.gold*(q2-1))))
# month turn: Bitcoin leg charged like MINT's own
exec(open("/home/user/mint/research/p226/review/a/r8_more.py").read().split("# --- BRK-MONTH")[1].split("three(\"BRK")[0].split("def month")[0].split("\n",1)[1])
def mo(rate):
    rb=P.btc.fillna(0); dd=rb.index; nb=((dd+D).month!=dd.month)|(dd.day<=3); g=gl.pct_change().fillna(0); i=pd.Series(np.arange(len(g)),g.index); pe=g.index.to_period("M"); ng=np.r_[pe[1:]!=pe[:-1],False]|((i-i.groupby(pe).transform("min"))<3).values; o=[]
    for x in (leg0(rb,nb,.001,365,rate),leg0(g,ng,.0005,252,0.)): o.append(x*(.10/365**.5/x.rolling(365,min_periods=90).std().shift(2)).clip(upper=3))
    return pd.concat(o,axis=1).mean(axis=1).fillna(0)["2005-04-04":]
def leg0(r,on,cost,ann,rate): v=r.ewm(halflife=20,min_periods=20).std().shift(2); h=(on*1.*.10/ann**.5/v).clip(upper=1.5).fillna(0); x=h*(r-rate)-h.diff().abs().fillna(0)*cost; return x["2005-01-01":].reindex(pd.date_range(max(x.index[0],pd.Timestamp("2005-01-01")),END-D)).fillna(0)
F=FU.reindex(P.index).fillna(.08/365)
for n_,r_ in (("no charge",0.),("3% a year",.03/365),("real funding",F)): m,n,w=stream(mo(r_)); show("BRK-MONTH Bitcoin pays "+n_,m,n)
