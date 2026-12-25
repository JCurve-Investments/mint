# Kraken, step A: all trades of thin pairs, 1 Jan 2023 to 30 June 2025 (no outcome computed). Smallest pairs first, until the page budget is used.
import json,sys,os,time,zlib,numpy as np,pandas as pd
from kridx import get,D
END=1751241600+86400
if __name__=="__main__":
    I=json.load(open(D+"kr_idx.json")); B=int(sys.argv[1]); os.makedirs(D+"kr",exist_ok=True)
    L=sorted([(v["id1"]-v["id0"],w) for w,v in I.items() if v["id1"] and v["id1"]-v["id0"]>300]); print(len(L),"pairs, trades",[L[int(len(L)*q)][0] for q in(.1,.25,.5,.75,.9)],flush=True)
    # spread the budget: quotes in turn, dollar-like quotes first
    pr={"USDT":0,"USDC":0,"GBP":1,"XBT":2,"AUD":2,"ETH":2,"EUR":1}; L=[x for x in L if x[0]<=90000]; L.sort(key=lambda x:(pr[x[1].split("/")[1]],zlib.crc32(x[1].encode())%997)); used=0
    for n,w in L:
        f=D+"kr/"+w.replace("/","_")+".parquet"
        if os.path.exists(f) or used+n//1000+1>B: continue
        v=I[w]; s=1672531200*10**9; R=[]
        while True:
            r=get(f"Trades?pair={v['key']}&count=1000&since={s}"); used+=1
            if not r: break
            x=r[[k for k in r if k!="last"][0]]; R+=[(float(a[0]),float(a[1]),a[2],a[3]=="s",a[6]) for a in x if a[2]<END]
            if len(x)<1000 or x[-1][2]>=END: break
            s=int(r["last"])
        pd.DataFrame(R,columns="p q t sell id".split()).drop_duplicates("id").to_parquet(f); print(w,n,len(R),"used",used,flush=True)
