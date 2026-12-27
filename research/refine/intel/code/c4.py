"""C4: headlines as a custody alarm (is the platform about to lock withdrawals?). Titles are never written out."""
from lib import *
N=heads(); T=N.title.fillna(""); O={}
DIS=r"(?i)insolven|solvency|bank run|withdraw|liquidity cri|liquidity crunch|liquidity issue|bankrupt|halt|suspend|freez|frozen|froze|paus"
# not about a safe-custody danger: listing/network maintenance wording is left in on purpose (it makes false alarms)
EV=[("FCoin","2020-02-17",r"\bFCoin"),("OKEx","2020-10-16",r"\bOKE?x\b"),("Cred","2020-10-28",r"\bCred\b"),("Thodex","2021-04-21","Thodex"),("Celsius","2022-06-13","Celsius"),("Babel","2022-06-17","Babel"),("CoinFLEX","2022-06-23","CoinFLEX"),("Voyager","2022-07-01","Voyager"),("Vauld","2022-07-04","Vauld"),("Zipmex","2022-07-20","Zipmex"),("ZB.com","2022-08-02",r"\bZB(\.com)?\b"),("Hotbit","2022-08-10","Hotbit"),("FTX","2022-11-08",r"\bFTX\b"),("BlockFi","2022-11-10","BlockFi"),("AAX","2022-11-13",r"\bAAX\b"),("Genesis","2022-11-16",r"\bGenesis\b(?! block)|Gemini"),("JPEX","2023-09-17","JPEX"),("WazirX","2024-07-18","WazirX")]
SAFE=dict(Binance=r"\bBinance(?!\.?US)",Coinbase="Coinbase",Kraken="Kraken",OKX=r"\bOKE?X\b",Bybit="Bybit",KuCoin="KuCoin",HTX=r"Huobi|\bHTX\b",Gemini="Gemini",Bitfinex="Bitfinex",Bitget="Bitget",CryptoCom=r"Crypto\.com",Bitstamp="Bitstamp",Deribit="Deribit")
fl=lambda s:s.replace("(?i)","")
def alarms(rx,k,since="2019-10-29",until="2025-02-01",dis=DIS,hrs=72):
    m=T.str.contains("(?i)"+rx,regex=True)&T.str.contains(dis,regex=True)&(N.t>=since)&(N.t<until); x=N[m]; out=[]; last=pd.Timestamp("2000-01-01"); t=x.t.values; s=x.source.values
    for i in range(len(x)):
        w=(t<=t[i])&(t>t[i]-np.timedelta64(hrs,"h"))
        if len(set(s[w]))>=k and pd.Timestamp(t[i])-last>pd.Timedelta("30D"): out.append(pd.Timestamp(t[i])); last=pd.Timestamp(t[i])
    return out,int(m.sum())
yrs=5.25
for k in (1,2,3):
    R=[]
    for n,dt,rx in EV:
        h=pd.Timestamp(dt); a,_=alarms(rx,k,since=str((h-pd.Timedelta("365D")).date()),until=str((h+pd.Timedelta("12D")).date())); men=int((T.str.contains("(?i)"+rx)&N.t.between(h-pd.Timedelta("30D"),h)).sum()); pre=[x for x in a if h-pd.Timedelta("30D")<=x<=h-pd.Timedelta("12h")]; allp=[x for x in a if x<=h-pd.Timedelta("12h")]
        R.append(dict(platform=n,halt=dt,headlines_30d_before=men,warned_within_30d=bool(pre),lead_days=float((h-pre[0])/pd.Timedelta("1D")) if pre else None,earlier_alarms_in_year=len(allp)-len(pre)))
    F={}
    for n,rx in SAFE.items():
        a,c=alarms(rx,k); bad=[pd.Timestamp(d) for q,d,_ in EV if (q=="OKEx" and n=="OKX") or (q=="Genesis" and n=="Gemini")]; f=[x for x in a if not any(b-pd.Timedelta("30D")<=x<=b+pd.Timedelta("60D") for b in bad)]; F[n]=dict(alarms=len(a),false=len(f),per_year=len(f)/yrs,last3=[str(x.date()) for x in f])
    R=pd.DataFrame(R); hit=int(R.warned_within_30d.sum()); O[f"k{k}"]=dict(hits=hit,of=len(R),hit_rate=hit/len(R),se=(hit/len(R)*(1-hit/len(R))/len(R))**.5,events=R.to_dict("records"),false=F,false_per_exchange_year=float(np.mean([v["per_year"] for v in F.values()])))
    print("k",k,"hits",hit,"/",len(R)); print(R.to_string()); print({n:(v["false"],round(v["per_year"],2)) for n,v in F.items()},"mean",O[f"k{k}"]["false_per_exchange_year"])
# money, points a year on the whole account: stake .5; rescue only the warned share; false alarms cost .15% of moved coins both ways + 14 days of pair income (7.5% a year on .5)
for k in (1,2,3):
    q=O[f"k{k}"]; fa=q["false_per_exchange_year"]
    for rate in (.005,.01,.02):
        for hr in (q["hit_rate"],max(0,q["hit_rate"]-1.64*q["se"]),min(1,q["hit_rate"]+1.64*q["se"])): pass
        g=lambda h,f:100*(rate*.5*h)-f*100*(.5*.0015+.5*.075*14/365); O[f"money k{k} rate{rate}"]=dict(saved=100*rate*.5*q["hit_rate"],false_alarm_cost=g(0,-fa)*1.0,net=g(q["hit_rate"],fa),net_low=g(max(0,q["hit_rate"]-1.64*q["se"]),fa)); print(k,rate,clean(O[f"money k{k} rate{rate}"]))
save("c4",O)
