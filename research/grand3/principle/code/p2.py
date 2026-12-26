import pandas as pd,numpy as np,csv,re,sys,json
D="/home/user/w/data/r3/principle/"
def px(s): return pd.read_csv(f"{D}y/{s}.csv",parse_dates=["date"]).drop_duplicates("date").set_index("date")
bill=pd.read_csv(D+"DTB3.csv",na_values=".",index_col=0,parse_dates=True).iloc[:,0].ffill()/100
def exc(s):
    p=px(s).adj; r=p.pct_change(); days=pd.Series(r.index,r.index).diff().dt.days.fillna(1)
    return (r-bill.reindex(r.index,method="ffill").shift()*days/365)
def auctions(term):
    o=set()
    for r in csv.DictReader(open(D+"auc/a2.csv")):
        if r["inflation_index_security"]!="No" or r["auction_date"]>"2025-06-30": continue
        m=re.match(r"(\d+)-Year",r["original_security_term"])
        t=int(m[1]); t=30 if t==29 else t
        if t==term: o.add(pd.Timestamp(r["auction_date"]))
    return sorted(o)
def midmonth():
    a30,a10=auctions(30),auctions(10); d={}
    for x in a10: d[x.to_period("M")]=x          # last 10-year auction of the month
    for x in a30: d[x.to_period("M")]=x
    return pd.Series(d).sort_index()
def legs(r,days,k=5):
    ix=r.index; v=r.values; o=[]
    for d in days:
        i=ix.searchsorted(d)
        if i>=len(ix) or i<k+1 or i+k>=len(ix): continue
        b=np.nansum(v[i-k+1:i+1]); a=np.nansum(v[i+1:i+1+k]); o.append((d,b,a))
    return pd.DataFrame(o,columns=["d","before","after"]).set_index("d")
COST=4*.0002+.003*7/365
def summ(L,cost=COST):
    s=(L.after-L.before-cost)*100; f=lambda x:[round(float(x.mean()),3),round(float(x.std()/len(x)**.5),3)]
    return dict(n=len(L),net_per_event=f(s),t=round(float(s.mean()/s.std()*len(s)**.5),2),before=f(L.before*100),after=f(L.after*100))
if __name__=="__main__":
    part=sys.argv[1]; a,b=dict(design=("2005","2013-12-31"),confirm=("2014","2025-06-30"))[part]
    M=midmonth(); days=[d for d in M if pd.Timestamp(a)<=d<=pd.Timestamp(b)]; O={}
    for s in ("TLT","IEF","ZB=F","ZN=F"): 
        r=exc(s) if s in("TLT","IEF") else px(s.replace("=","_")).close.pct_change()
        r=r[:b]; O[s]=summ(legs(r,days))
    r=exc("TLT")[:b]
    # planted: 0.6% per event
    p=r.copy()
    for d in days:
        i=p.index.searchsorted(d)
        if i+5<len(p): p.iloc[i-4:i+1]-=.0006; p.iloc[i+1:i+6]+=.0006
    O["planted .6"]=summ(legs(p,days))
    rng=np.random.default_rng(1); sh=[]
    seg=r[a:b]
    for _ in range(200):
        k=int(rng.integers(8,len(seg)-8)); q=pd.Series(np.roll(seg.values,k),seg.index); sh.append(summ(legs(q,days))["net_per_event"][0])
    O["shifts"]=dict(mean=round(np.mean(sh),3),sd=round(np.std(sh),3),share_at_or_above=round(np.mean([x>=O["TLT"]["net_per_event"][0] for x in sh]),3))
    if part=="design":   # months with no 10/30-year auction, 2002-2008: same trading-day-of-month as the auctions around
        dom=int(np.median([d.day for d in days])); pl=[pd.Timestamp(y,m,dom) for y in range(2002,2009) for m in range(1,13) if pd.Period(f"{y}-{m:02d}") not in M.index and y>=2005]
        O["no-auction months 2005-08"]=summ(legs(r,pl))
    y=(legs(r,days).eval("after-before")*100).groupby(lambda d:d.year).sum(); O["years"]=y.round(1).to_dict()
    json.dump(O,open(f"../out/p2_{part}.json","w"),indent=1); print(json.dumps(O,indent=0))
