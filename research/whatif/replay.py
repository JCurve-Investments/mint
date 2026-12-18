"""What-if replay of the recorded paper trades A-D against Kraken's real 1-minute candles. Read-only: it never touches the engine or any state."""
import sys, json, glob, math, random, pickle, os
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "/home/user/work/mint")
from paper.venue import KrakenFutures as Venue
R="/home/user/work/mint"; CACHE="/tmp/claude-0/s/829126457879/scratchpad/whatif/candles.pkl"
def P(s): return datetime.fromisoformat(s)
trades, sigs = [], {}
for f in sorted(glob.glob(f"{R}/paper/validation/ledger/*.jsonl")):
    for l in open(f):
        try: r=json.loads(l)
        except Exception: continue
        if r.get("type")=="trade" and not r.get("control") and r["portfolio"] in "ABCD": trades.append(r)
        if r.get("type")=="signal": sigs[r["event_id"]]=r
trades.sort(key=lambda t:t["entry_time"])
if os.path.exists(CACHE): C=pickle.load(open(CACHE,"rb"))
else:
    v=Venue(); C={}
    t0=min(P(t["entry_time"]) for t in trades)-timedelta(hours=1); t1=datetime.now(timezone.utc)
    for sym in ("PF_XBTUSD","PF_PAXGUSD"):
        out=[]; cur=t0
        while cur<t1:
            nxt=min(cur+timedelta(days=1),t1); out+=v.candles(sym,"1m",cur,nxt); cur=nxt
        d={}; 
        for c in out: d[c[0]]=c
        C[sym]=sorted(d.values()); print(sym,len(C[sym]),C[sym][0][0],C[sym][-1][0])
    pickle.dump(C,open(CACHE,"wb"))
IDX={s:{c[0]:i for i,c in enumerate(cs)} for s,cs in C.items()}
S_EXTRA=0.0003; HALF=0.0001
def replay(t, ms=1.0, mt=1.0, mw=1.0, be=False, fee=None, cap=5000.0):
    side=t["side"]; e=t["entry_price"]; sd=abs(e-t["stop"]); td=abs(t["target"]-e)
    stop=e-side*sd*ms; target=e+side*td*mt
    qty=t["qty"]/ms; qty=min(qty, cap/e) if ms!=1.0 else qty
    t0=P(t["entry_time"]); em=t0.replace(second=0,microsecond=0); ex=P(t["expiry"]); win=(ex-t0)*mw; expiry=t0+win
    cs=C[t["symbol"]]; i=IDX[t["symbol"]].get(em)
    if i is None: return None
    cur_stop=stop; reason=None
    for c in cs[i+1:]:
        ct,o,h,l,cl=c
        if ct>=expiry: break
        hs=(l<=cur_stop) if side>0 else (h>=cur_stop); ht=(h>=target) if side>0 else (l<=target)
        if hs:
            gap=(o<cur_stop) if side>0 else (o>cur_stop); base=o if gap else cur_stop; px=base*(1-side*S_EXTRA); reason="stop"; when=ct; break
        if ht: px=target*(1-side*S_EXTRA); reason="target"; when=ct; break
        if be and not (cur_stop==e):
            if (h>=e+side*td*mt*0.5) if side>0 else (l<=e+side*td*mt*0.5): cur_stop=e
    if reason is None:
        j=IDX[t["symbol"]].get((expiry+timedelta(minutes=2)).replace(second=0,microsecond=0))
        if j is None: j=len(cs)-1
        mid=cs[j][4]; px=mid*(1-side*(S_EXTRA+HALF)); reason="time"; when=cs[j][0]
    tk=fee if fee is not None else t["entry_fee"]/(t["qty"]*e)
    ef=qty*e*tk; xf=qty*px*(tk if fee is None else fee); gross=side*(px-e)*qty
    hold_old=max(1e-9,(P(t["exit_time"])-t0).total_seconds()); hold_new=max(0,(when-t0).total_seconds())
    fund=t["funding"]*(qty/t["qty"])*(hold_new/hold_old)
    return {"net":gross-ef-xf+fund,"gross":gross,"reason":reason,"px":px,"when":when}
