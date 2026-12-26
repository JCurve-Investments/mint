import re,subprocess,os
D="/home/user/w/data/r3/principle/k/"; U=[]
for p in "USDCUSDT BUSDUSDT TUSDUSDT PAXUSDT USDPUSDT USDSUSDT USDSBUSDT FDUSDUSDT DAIUSDT SUSDUSDT USTUSDT EURIUSDT AEURUSDT XUSDUSDT USD1USDT WBTCBTC WBETHETH BETHETH BNSOLSOL RENBTCBTC EURUSDT".split():
    t=subprocess.run(["curl","-s",f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/spot/monthly/klines/{p}/1m/"],capture_output=True,text=True).stdout
    n=[m for m in re.findall(rf"({p}-1m-(\d{{4}}-\d\d)\.zip)<",t) if m[1]<="2025-06"]; print(p,len(n),n[0][1] if n else "",n[-1][1] if n else ""); U+=[f"https://data.binance.vision/data/spot/monthly/klines/{p}/1m/{m[0]}" for m in n]
open(D+"../p5_urls.txt","w").write("\n".join(U)); print(len(U))
