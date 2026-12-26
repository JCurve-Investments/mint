import re,urllib.request,random,collections
from concurrent.futures import ThreadPoolExecutor
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def ls(p,delim=False,marker=""):
    return urllib.request.urlopen(f"{B}?{'delimiter=/&' if delim else ''}prefix={p}{'&marker='+urllib.parse.quote(marker) if marker else ''}",timeout=60).read().decode()
import urllib.parse
S=[];m=""
while True:
    b=ls("data/spot/daily/klines/",True,m);S+=re.findall(r"<Prefix>data/spot/daily/klines/([^/<]+)/</Prefix>",b)
    if "<IsTruncated>true" not in b: break
    m=re.findall(r"<NextMarker>([^<]+)</NextMarker>",b)[-1]
S=sorted(set(S));print(len(S),[s for s in S if not s.isascii()][:10])
P=[s for s in S if s.endswith(("USDC","FDUSD","TUSD","USD1")) and s[:-4]+"USDT" in S or s.endswith("FDUSD") and s[:-5]+"USDT" in S]
print("thin pairs",len(P))
def lm(a):
    s,k,d=a;n=f"data/spot/daily/{'aggTrades/'+s if k=='aggTrades' else 'klines/'+s+'/'+k}/{s}-{k}-{d}.zip"
    x=ls(urllib.parse.quote(n));r=re.findall(r"<Key>[^<]*zip</Key><LastModified>([^<]*)<",x);z=re.findall(r"<Size>(\d+)<",x);return (s,k,d,r[0] if r else None,int(z[0]) if z else 0)
random.seed(1);U=random.sample(P,60);J=[(s,k,d) for d in("2026-12-17","2026-12-19","2026-12-21","2026-12-22","2026-12-23","2026-12-24") for s in U+[x for x in("USDCUSDT","BTCUSDT")] for k in("1m","aggTrades")]
with ThreadPoolExecutor(8) as ex: R=list(ex.map(lm,J))
import datetime
for d in sorted({j[2] for j in J}):
  for k in("1m","aggTrades"):
    v=[r for r in R if r[2]==d and r[1]==k];t=sorted(r[3][5:16] for r in v if r[3]);print(d,k,"there",len(t),"missing",len(v)-len(t),"first",t[:1],"median",t[len(t)//2:len(t)//2+1],"last",t[-3:])
