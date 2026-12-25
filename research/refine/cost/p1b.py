"""Part 1, second round: coins as collateral, T-bills accepted as margin, the CME future, break-even funding, exchange failure."""
from p1 import *
O={}
def cme(M):
    """yearly gap between the CME front future and the coin at 16:00 New York; median of 5 sessions, used from the next day; days with under 5 days to expiry left out"""
    b=pd.read_csv(f"{RAW}/b1/BTCF.csv",parse_dates=["date"]).set_index("date").close; b=b[b.index<END]; h=pd.read_csv("/tmp/ext/coinbase_btcusd_1h.csv",parse_dates=["open_time"]).set_index("open_time").close; h=h[h.index<END]
    t=(b.index+pd.Timedelta("16h")).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)-pd.Timedelta("1h"); s=h.reindex(t).values
    def lastfri(y,m): e=pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0); return e-pd.Timedelta(days=(e.dayofweek-4)%7)
    ex=[]
    for d in b.index:
        e=lastfri(d.year,d.month); 
        if d>=e: n=d+pd.offsets.MonthBegin(1); e=lastfri(n.year,n.month)
        ex.append((e-d).days)
    ex=np.array(ex); g=pd.Series((b.values/s-1)*365/ex,b.index); g[ex<5]=np.nan; g=g.dropna().rolling(5).median().shift(1); return g
g=cme(None); print("CME gap by year",(100*g.groupby(g.index.year).mean()).round(1).to_dict())
for F in (.03,"actual"):
    M=real(F); c=mint(M); wb,wg=c["wb"],c["wg"]; R=k.ledger(M,wb,wg,"recorded"); o=O[str(F)]={}
    V={}
    for v in ("binance","deribit","kraken40","broker"):
        V|={f"A cash margin {v}":dict(design="A",venue=v),f"A coins as margin {v}":dict(design="A",venue=v,pair_margin=.025),f"DB coins as margin {v}":dict(design="DB",venue=v,pair_margin=.025),f"DC coins as margin {v}":dict(design="DC",venue=v,pair_margin=.025),f"B {v}":dict(design="B",venue=v)}
    V|={"C":dict(design="C"),"C T-bills as margin":dict(design="C",margin=0.),"C half posted":dict(design="C",margin=.5)}
    for n,v in V.items():
        L=k.ledger(M,wb,wg,v); o[n]={w:row(L[s:e],R.total[s:e]) for w,(s,e) in W.items()}; z=o[n]
        print(F,f"{n:28s}",*[f"{w} {z[w]['gain']:+.2f}({z[w]['se']:.2f}) fall {z[w]['fall']:.1f}|" for w in W],f"exch {z['2020']['on_exchange']:.0f}/{z['2020']['on_exchange_max']:.0f}")
# CME: funding replaced by the gap; commission and roll .05% a month on the contracts held
M=real("actual"); c=mint(M); fg=g.reindex(M.days).ffill(limit=10); 
M2=real("actual"); M2.fund=(fg+.006).fillna(.03).values; R3=k.ledger(real(.03),c["wb"],c["wg"],"recorded").total; RA=k.ledger(M,c["wb"],c["wg"],"recorded").total
for mg in (0.,.4):
    L=k.ledger(M2,c["wb"],c["wg"],dict(design="C",margin=mg)); 
    for w,(s,e) in list(W.items())[:2]: O[f"CME margin{mg} {w}"]=dict(vs3=row(L[s:e],R3[s:e]),vsactual=row(L[s:e],RA[s:e])); print("CME margin",mg,w,"vs recorded 3%",round(O[f"CME margin{mg} {w}"]["vs3"]["gain"],2),"vs recorded real funding",round(O[f"CME margin{mg} {w}"]["vsactual"]["gain"],2),round(O[f"CME margin{mg} {w}"]["vsactual"]["se"],2),"financing",round(O[f"CME margin{mg} {w}"]["vs3"]["funding"],2))
# grid: flat funding x flat T-bills, 2020-2025 holdings; gain over the recorded pair at the SAME funding and T-bills
gr={}
for F in (0,.02,.03,.04,.05,.075,.10,.135):
    for T in (0.,.02,.04,.05):
        M=real(F); M.ir=np.full(M.n,max(T-.0025,0)/365); s,e=W["2020"]; R=k.ledger(M,wb,wg,"recorded").total[s:e]
        gr[f"{F}/{T}"]={n:36500*(k.ledger(M,wb,wg,v).total[s:e]-R).mean() for n,v in dict(A_real=dict(venue="binance"),A_coin=dict(venue="binance",pair_margin=.025),B=dict(design="B",venue="binance"),B_broker=dict(design="B",venue="broker"),C=dict(design="C")).items()}
for q,z in gr.items(): print(q,{a:round(b,2) for a,b in z.items()})
O["grid"]=gr; json.dump(clean(O),open(f"{OUT}/p1b.json","w"))
