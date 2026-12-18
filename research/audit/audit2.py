import json,random,collections,statistics as S
ev=json.load(open("/home/user/work/mint/data/seen_events.json"))["events"]
rng=random.Random(5); R=[]
for e in ev:
    p=e.get("prediction") or {}; f=p.get("forecast") or {}; o=e.get("outcome") or {}; r=o.get("result") or {}
    if "made after the event" in (f.get("note") or "") or not f: continue
    d=p.get("direction")
    if d not in("up","down") or r.get("verdict") not in("hit","miss") or not r.get("final"): continue
    side=1 if d=="up" else -1; dec=side if r["verdict"]=="hit" else -side   # the direction the price actually decided
    R.append(dict(id=e["id"],asset=e["asset"],factor=e["factor"],state=e["state"],side=side,dec=dec,prob=f.get("probability"),delay=o.get("delay_hours"),
                  conf=(e.get("analysis") or {}).get("confidence"),by=p.get("by"),sim=len(p.get("similar") or []),t=e["first_seen"][:10],
                  size=r.get("size"),thr=r.get("threshold"),mid=f.get("mid"),peak=r.get("peak")))
print("decisive live forecasts (hit or miss):",len(R)); 
def rate(rows): return sum(r["side"]==r["dec"] for r in rows)/len(rows) if rows else float('nan')
def perm(rows,n=3000):
    if len(rows)<15: return None
    byA=collections.defaultdict(list)
    for i,r in enumerate(rows): byA[r["asset"]].append(i)
    obs=rate(rows); sides=[r["side"] for r in rows]; null=[]
    for _ in range(n):
        sd=sides[:]
        for a,idx in byA.items():
            pool=[sides[i] for i in idx]; rng.shuffle(pool)
            for i,s in zip(idx,pool): sd[i]=s
        null.append(sum(sd[i]==rows[i]["dec"] for i in range(len(rows)))/len(rows))
    return obs,S.mean(null),sum(x>=obs for x in null)/n
def show(nm,rows):
    t=perm(rows)
    print(f"{nm:38s} n={len(rows):3d} hit={rate(rows):.0%}"+(f" | chance(same mix & market)={t[1]:.0%} p={t[2]:.3f}" if t else ""))
print("\nbase rates of the decisive move (what price actually did):")
for a in("Bitcoin","Gold"):
    x=[r for r in R if r["asset"]==a]; print(f"  {a}: decisive UP {sum(r['dec']>0 for r in x)}, DOWN {sum(r['dec']<0 for r in x)}; MINT predicted UP {sum(r['side']>0 for r in x)}, DOWN {sum(r['side']<0 for r in x)}")
print("\n== MINT's own hit/miss, forecast-time start ==")
show("ALL",R)
for a in("Bitcoin","Gold"): show(a,[r for r in R if r["asset"]==a])
show("predicted UP",[r for r in R if r["side"]>0]); show("predicted DOWN",[r for r in R if r["side"]<0])
for s in("alerted","context","rejected"): show("state "+s,[r for r in R if r["state"]==s])
print("\n== by stated probability ==")
for lo,hi in((0,.5),(.5,.55),(.55,.6),(.6,.7),(.7,1.01)): 
    x=[r for r in R if r["prob"] is not None and lo<=r["prob"]<hi]; 
    if x: show(f"prob {lo:.2f}-{min(hi,1):.2f}",x)
print("\n== by LLM confidence =="); 
for c in("high","medium","low"): show(c,[r for r in R if r["conf"]==c])
print("\n== by delay =="); 
for lo,hi in((0,.5),(.5,2),(2,1e9)): show(f"delay {lo}-{hi if hi<1e8 else 'inf'}h",[r for r in R if r["delay"] is not None and lo<=r["delay"]<hi])
print("\n== by number of similar past events used =="); 
for lo,hi in((0,1),(1,3),(3,7)): show(f"similar {lo}-{hi-1}",[r for r in R if lo<=r["sim"]<hi])
print("\n== by factor ==")
for f in sorted({r["factor"] for r in R}): show(f,[r for r in R if r["factor"]==f])
print("\n== lazy baselines on the same decisive events =="); 
print(f"  always DOWN hit={sum(r['dec']<0 for r in R)/len(R):.0%} | always UP hit={sum(r['dec']>0 for r in R)/len(R):.0%} | MINT hit={rate(R):.0%}")
print("\n== time clustering: events per day on decisive set (top days) ==", collections.Counter(r["t"] for r in R).most_common(5))
json.dump(R,open("/tmp/claude-0/s/829126457879/scratchpad/audit2_rows.json","w"))
