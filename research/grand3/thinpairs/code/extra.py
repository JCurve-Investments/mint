"""Second numbers named in FROZEN.md that need their own run: coin quotes; money by period; FDUSD's own price; the worst fills."""
import glob; from attack import money; from confirm import *
O=json.load(open("../out/attack.json")); z=pd.read_parquet(f"{D}fills_confirm.parquet"); I=pd.read_csv("../out/months_confirm.csv",index_col=0); use=I.index[I.pairs>=20]
for W,N in ((1000,20),(2500,20),(10000,20),(10000,40)): O[f"money by period W={W} N={N}"]=money(z,I,use,f"top{N}",W,N)
ms=sorted(f[-15:-8] for f in glob.glob(D+"tb_*.parquet")); A=[]
for d,D_ in ((.05,2),(.05,60),(.08,2)):
    v=[]
    for m in ms:
        q=fills(pd.read_parquet(f"{D}tb_{m}.parquet").assign(m=m),d=d,D=D_); ok,_,_=table(m,["BTC","ETH","BNB"]); s=ok.stack(); s=set(s[s].index); v.append(q[[(int(a),b) in s for a,b in zip(q.day,q.pair)]])
    v=pd.concat(v); O[f"BTC, ETH, BNB quotes, depth {d}, {D_} s"]=dict(cl(v),months=ms) if D_==2 and d==.05 else cl(v)
    if d==.05 and D_==2: O["coin quotes by quote"]={k:cl(g) for k,g in v.groupby("q")}
w=z.nsmallest(5,"net")[["pair","t","net","F2","F0","x2"]]; w["t"]=pd.to_datetime(w.t,unit="s").astype(str); O["worst five"]=w.to_dict("records")
json.dump(O,open("../out/attack.json","w"),indent=1,default=float); [print(k,json.dumps(v,default=float)) for k,v in O.items() if k.startswith(("money by","BTC","coin q","worst"))]
