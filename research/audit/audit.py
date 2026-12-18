import json,collections,statistics as S,sys
ev=json.load(open("/home/user/work/mint/data/seen_events.json"))["events"]
H=["h1","h5","h10","d1","h36","d2","h84","d5","d7"]; HH={"h1":1,"h5":5,"h10":10,"d1":24,"h36":36,"d2":48,"h84":84,"d5":120,"d7":168}
R=[]
for e in ev:
    p=e.get("prediction") or {}; f=p.get("forecast") or {}; o=e.get("outcome") or {}
    if "made after the event" in (f.get("note") or "") or not f: continue
    d=p.get("direction")
    if d not in("up","down"): continue
    side=1 if d=="up" else -1
    mv={h:(o.get(h) or {}).get("move") for h in H}
    R.append(dict(id=e["id"],asset=e["asset"],factor=e["factor"],state=e["state"],side=side,prob=f.get("probability"),win=f.get("window_hours"),
        mid=f.get("mid"),sigma=f.get("sigma"),delay=o.get("delay_hours"),pre=o.get("moved_before_mint"),by=p.get("by"),agree=f.get("agree"),sim=f.get("similar"),
        mv=mv,first=e["first_seen"],conf=(e.get("analysis") or {}).get("confidence"),impact=(e.get("decision") or {}).get("impact")))
print("live directional forecasts:",len(R), collections.Counter(r["state"] for r in R))
def sret(r,h): 
    m=r["mv"].get(h); return None if m is None else r["side"]*m
def block(name,rows,hs=("h5","d1","d2","d7")):
    out=[]
    for h in hs:
        v=[sret(r,h) for r in rows if sret(r,h) is not None]
        if len(v)<5: continue
        out.append(f"{h}: n={len(v)} hit={sum(x>0 for x in v)/len(v):.0%} mean={S.mean(v):+.2f}% med={S.median(v):+.2f}%")
    print(f"{name:34s}"," | ".join(out))
print("\n== overall (signed move in the predicted direction) =="); block("all live",R,H)
print("\n== baselines: always-down / always-up (same events, same horizons) ==")
for nm,sd in (("always DOWN",-1),("always UP",1)):
    out=[]
    for h in ("h5","d1","d2","d7"):
        v=[sd*r["mv"][h] for r in R if r["mv"].get(h) is not None]; out.append(f"{h}: hit={sum(x>0 for x in v)/len(v):.0%} mean={S.mean(v):+.2f}%")
    print(f"{nm:34s}"," | ".join(out))
print("\n== by direction predicted =="); 
for s,nm in((1,"predicted UP"),(-1,"predicted DOWN")): block(nm,[r for r in R if r["side"]==s])
print("\n== by asset =="); 
for a in ("Bitcoin","Gold"): block(a,[r for r in R if r["asset"]==a])
print("\n== by state =="); 
for s in ("alerted","context","rejected"): block(s,[r for r in R if r["state"]==s])
print("\n== by stated probability =="); 
for lo,hi in((0,.5),(.5,.55),(.55,.6),(.6,.7),(.7,1.01)):
    rows=[r for r in R if r["prob"] is not None and lo<=r["prob"]<hi]; 
    if rows: block(f"prob {lo:.2f}-{min(hi,1):.2f}",rows)
print("\n== by delay (hours between event start and MINT seeing it) =="); 
for lo,hi in((0,.5),(.5,2),(2,6),(6,24),(24,1e9)):
    rows=[r for r in R if r["delay"] is not None and lo<=r["delay"]<hi]; 
    if rows: block(f"delay {lo}-{hi if hi<1e8 else 'inf'}h",rows)
print("\n== did the price ALREADY move in the predicted direction before MINT? ==")
for nm,fn in(("already moved WITH prediction",lambda r:r["pre"] is not None and r["side"]*r["pre"]>1.0),("already moved AGAINST",lambda r:r["pre"] is not None and r["side"]*r["pre"]<-1.0),("little pre-move (|x|<=1%)",lambda r:r["pre"] is not None and abs(r["pre"])<=1.0)):
    block(nm,[r for r in R if fn(r)])
print("\n== by factor =="); 
for fct in sorted({r["factor"] for r in R}): block(fct,[r for r in R if r["factor"]==fct],("d1","d2","d7"))
print("\n== by method =="); 
for b in sorted({str(r["by"]) for r in R}): block(b,[r for r in R if str(r["by"])==b],("d1","d2","d7"))
print("\n== by LLM confidence =="); 
for c in sorted({str(r["conf"]) for r in R}): block(c,[r for r in R if str(r["conf"])==c],("d1","d2","d7"))
json.dump(R,open("/tmp/claude-0/s/829126457879/scratchpad/audit_rows.json","w"))
