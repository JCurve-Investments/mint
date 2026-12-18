#!/usr/bin/env python3
"""MINT forward what-if trial. READ-ONLY: reads the saved ledger from GitHub (git, origin/main) and Kraken's public 1-minute
candles. It changes nothing in the repo, the engine or any state.
Usage: python3 trial_report.py [--repo /path/to/mint/clone] [--cutoff 2026-12-18T04:17:30+00:00]
Rules frozen on 2026-12-18 (see TRIAL_PLAN.md). Do not edit the variants or the pass/fail test while the trial runs."""
import argparse, json, random, subprocess, sys, urllib.request, collections
from datetime import datetime, timedelta, timezone
ap=argparse.ArgumentParser(); ap.add_argument("--repo",default="/home/user/work/mint"); ap.add_argument("--cutoff",default="2026-12-18T04:17:30+00:00"); ap.add_argument("--quiet",action="store_true")
a=ap.parse_args(); CUT=datetime.fromisoformat(a.cutoff); NOW=datetime.now(timezone.utc)
def P(s): return datetime.fromisoformat(s)
def git(*args): return subprocess.run(["git","-C",a.repo,*args],capture_output=True,text=True,check=False).stdout
git("fetch","-q","origin","main")
trades=[]; sigs={}
d=CUT.date()-timedelta(days=1)
days=[]; 
while d<=NOW.date(): days.append(d.isoformat()); d+=timedelta(days=1)
for day in days:
    for line in git("show",f"origin/main:paper/validation/ledger/{day}.jsonl").splitlines():
        try: r=json.loads(line)
        except Exception: continue
        if r.get("type")=="trade" and not r.get("control") and r["portfolio"] in "ABCD" and P(r["entry_time"])>CUT: trades.append(r)
        if r.get("type")=="signal": sigs[r["event_id"]]=r
trades.sort(key=lambda t:t["entry_time"])
if not trades: print(f"No closed trades yet after the cutoff {a.cutoff}. Nothing to evaluate."); sys.exit(0)
BASE="https://futures.kraken.com"
def candles(sym,start,end):
    out,frm,to={},int(start.timestamp()),int(end.timestamp())
    for _ in range(60):
        try: dd=json.load(urllib.request.urlopen(f"{BASE}/api/charts/v1/trade/{sym}/1m?from={frm}&to={to}",timeout=30))
        except Exception as e: print("candle fetch failed:",e); sys.exit(1)
        b=[]
        for c in dd.get("candles") or []:
            t=datetime.fromtimestamp(int(c["time"])/1000,timezone.utc); o,h,l,cl=(float(c[k]) for k in ("open","high","low","close"))
            if l<=min(o,cl) and h>=max(o,cl): out[t]=(t,o,h,l,cl); b.append(t)
        if not dd.get("more_candles") or not b: break
        frm=int(max(b).timestamp())+1
    return sorted(out.values())
t0=min(P(t["entry_time"]) for t in trades)-timedelta(hours=1)
C={s:candles(s,t0,NOW) for s in ("PF_XBTUSD","PF_PAXGUSD")}; IDX={s:{c[0]:i for i,c in enumerate(cs)} for s,cs in C.items()}
SX,HALF=0.0003,0.0001
def replay(t,ms=1.0,mt=1.0,mw=1.0,be=False,fee=None):
    side=t["side"]; e=t["entry_price"]; sd=abs(e-t["stop"]); td=abs(t["target"]-e); stop=e-side*sd*ms; target=e+side*td*mt; qty=t["qty"]
    t_in=P(t["entry_time"]); em=t_in.replace(second=0,microsecond=0); expiry=t_in+(P(t["expiry"])-t_in)*mw
    cs=C[t["symbol"]]; i=IDX[t["symbol"]].get(em)
    if i is None: return None
    cur=stop; reason=None
    for ct,o,h,l,cl in cs[i+1:]:
        if ct>=expiry: break
        hs=(l<=cur) if side>0 else (h>=cur); ht=(h>=target) if side>0 else (l<=target)
        if hs: base=o if ((o<cur) if side>0 else (o>cur)) else cur; px=base*(1-side*SX); reason="stop"; when=ct; break
        if ht: px=target*(1-side*SX); reason="target"; when=ct; break
        if be and cur!=e and ((h>=e+side*td*0.5) if side>0 else (l<=e+side*td*0.5)): cur=e
    if reason is None:
        j=IDX[t["symbol"]].get((expiry+timedelta(minutes=2)).replace(second=0,microsecond=0))
        if j is None: return None                      # window not finished in the data yet: skip rather than guess
        px=cs[j][4]*(1-side*(SX+HALF)); reason="time"; when=cs[j][0]
    tk=fee if fee is not None else t["entry_fee"]/(qty*e)
    hold_old=max(1e-9,(P(t["exit_time"])-t_in).total_seconds()); fund=t["funding"]*(max(0,(when-t_in).total_seconds())/hold_old)
    return {"net":side*(px-e)*qty-qty*e*tk-qty*px*tk+fund,"reason":reason}
base={}
for t in trades:
    r=replay(t)
    if r: base[id(t)]=r
T=[t for t in trades if id(t) in base]
rec=sum(t["net_pnl"] for t in T); rep=sum(base[id(t)]["net"] for t in T); match=sum(1 for t in T if base[id(t)]["reason"]==t["exit_reason"].split(" ")[0])
ev=collections.defaultdict(list)
for t in T: ev[t["event_id"]].append(t)
events=sorted(ev,key=lambda e:min(x["entry_time"] for x in ev[e])); half=len(events)//2; H1,H2=set(events[:half]),set(events[half:])
VAR=[("Idea 1: min confidence 65%",lambda t:(t.get("probability") or 0)>=0.65,{}),("Idea 2: breakeven stop at half-way",lambda t:True,{"be":True})]
random.seed(11)
def delta(inc,kw,evs):
    d=0
    for e in evs:
        for t in ev[e]:
            d+=(replay(t,**kw)["net"] if inc(t) else 0)-base[id(t)]["net"]
    return d
print(f"MINT forward trial report  (cutoff {a.cutoff}, evaluated {NOW:%Y-%m-%d %H:%M} UTC)")
print(f"New closed trades replayed: {len(T)} from {len(events)} independent events (goal: 50 events)  | progress {min(100,round(100*len(events)/50))}%")
print(f"Fidelity check, current rules replayed vs actually recorded: exits match {match}/{len(T)}, net replay ${rep:.0f} vs recorded ${rec:.0f}")
print(f"Current rules on these trades: net ${rep:.0f}, wins {sum(1 for t in T if base[id(t)]['net']>0)}/{len(T)}, worst trade ${min(base[id(t)]['net'] for t in T):.0f}")
print()
print(f"{'variant':36}{'trades':>7}{'net$':>8}{'vs current':>11}{'97.5% range':>18}{'1st half':>9}{'2nd half':>9}{'worst':>7}  verdict")
for name,inc,kw in VAR:
    res=[(replay(t,**kw)["net"] if inc(t) else None) for t in T]
    n=sum(1 for r in res if r is not None); net=sum(r for r in res if r is not None); d=delta(inc,kw,events)
    bs=sorted(delta(inc,kw,[random.choice(events) for _ in events]) for _ in range(2000)) if events else [0]
    lo,hi=bs[int(.0125*len(bs))],bs[int(.9875*len(bs))-1]
    d1=delta(inc,kw,H1) if H1 else 0; d2=delta(inc,kw,H2) if H2 else 0
    worst=min([r for r in res if r is not None] or [0]); wbase=min(base[id(t)]["net"] for t in T)
    enough=len(events)>=50
    ok=enough and lo>0 and d1>0 and d2>0 and worst>=wbase-1
    verdict="PASS" if ok else ("not enough data yet" if not enough else "FAIL")
    print(f"{name:36}{n:>7}{net:>8.0f}{d:>11.0f}   [{lo:>6.0f},{hi:>6.0f}]{d1:>9.0f}{d2:>9.0f}{worst:>7.0f}  {verdict}")
print("\nPass test (frozen): >=50 events, 97.5% bootstrap range above zero, positive in both halves, worst trade not worse than current rules.")
print("Reminder: this is a replay of trades the current rules took. Nothing live is changed.")
