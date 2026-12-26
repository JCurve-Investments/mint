# Kraken: which pairs have a dollar twin, and how many trades each made between 1 Jan 2023 and 30 June 2025 (trade numbers only)
import json,time,urllib.request,random
D="/home/user/w/data/r3/thinpairs/"; API="https://api.kraken.com/0/public/"
def get(u):
    for k in range(8):
        try:
            r=json.loads(urllib.request.urlopen(urllib.request.Request(API+u,headers={"User-Agent":"python"}),timeout=30).read())
            if not r["error"]: time.sleep(1.05); return r["result"]
            if "Rate" in str(r["error"]) or "Too many" in str(r["error"]): time.sleep(6+4*k); continue
            return None
        except Exception: time.sleep(3+k)
if __name__=="__main__":
    P=get("AssetPairs"); W={p["wsname"]:(k,p) for k,p in P.items() if "wsname" in p}; FI={"EUR","GBP","AUD","CAD","CHF","JPY","USD","ZUSD","USDT","USDC","DAI","PYUSD","EURC","USD1","EURCV","EUROP","FIDD","AUSD","RLUSD","USDQ","USDR","USDD","PAXG","XAUT","TBTC","WBTC","USDG","USDS","TUSD","EURQ","EURR","EURT"}
    L=[(w,k) for w,(k,p) in W.items() if w.split("/")[1] in ("USDT","USDC","GBP","XBT","ETH","AUD","EUR") and w.split("/")[0] not in FI and w.split("/")[0]+"/USD" in W]; random.seed(5); E=[x for x in L if x[0].endswith("/EUR")]; random.shuffle(E); L=[x for x in L if not x[0].endswith("/EUR")]+E[:200]; O={}
    print(len(L),flush=True)
    for w,k in L:
        a=get(f"Trades?pair={k}&count=1&since=1672531200000000000"); b=get(f"Trades?pair={k}&count=1&since=1751241600000000000")      # 1 Jan 2023, 30 June 2025
        f=lambda r:(r[[x for x in r if x!="last"][0]] or [None])[0] if r else None
        x,y=f(a),f(b)
        if x: O[w]=dict(key=k,first=x[2],id0=x[6],id1=y[6] if y else None,usdkey=W[w.split("/")[0]+"/USD"][0],step=10.**-P[k]["pair_decimals"])
        json.dump(O,open(D+"kr_idx.json","w"))
