import sys, random, json, collections
sys.path.insert(0,"/tmp/claude-0/s/829126457879/scratchpad/whatif")
import replay as R
random.seed(7)
T=R.trades
base={id(t):R.replay(t) for t in T}
ev=collections.defaultdict(list)
for t in T: ev[t["event_id"]].append(t)
events=list(ev)
RT=0.175  # round-trip cost % of notional (fees + slippage), measured from the recorded trades
def mv(t): s=R.sigs.get(t["event_id"]); return abs(s["mid_pct"]) if s else None
def run(name, include=lambda t:True, **kw):
    res={}
    for t in T:
        if not include(t): res[id(t)]=None; continue
        res[id(t)]=R.replay(t,**kw)
    def tot(es,vals=None):
        return sum((res[id(t)]["net"] if res[id(t)] else 0)-base[id(t)]["net"] for e in es for t in ev[e])
    n=sum(1 for t in T if res[id(t)]); net=sum(res[id(t)]["net"] for t in T if res[id(t)]); w=sum(1 for t in T if res[id(t)] and res[id(t)]["net"]>0)
    delta=tot(events)
    boots=sorted(tot([random.choice(events) for _ in events]) for _ in range(3000))
    lo,hi=boots[int(.025*3000)],boots[int(.975*3000)]
    up=sum(1 for e in events if tot([e])>0.5); dn=sum(1 for e in events if tot([e])<-0.5)
    return (name,n,w,round(net),round(delta),round(lo),round(hi),up,dn)
rows=[]
rows.append(run("BASELINE (current rules, replayed)"))
for f in (0.60,0.65,0.70): rows.append(run(f"min confidence {int(f*100)}% (now 55%)", include=lambda t,f=f:(t.get("probability") or 0)>=f))
for k in (3,5,8): rows.append(run(f"forecast move >= {k}x round-trip cost ({k*RT:.2f}%)", include=lambda t,k=k:(mv(t) or 0)>=k*RT))
for m in (0.5,0.75,1.25): rows.append(run(f"stop distance x{m}", ms=m))
for m in (0.5,0.75,1.25): rows.append(run(f"target distance x{m}", mt=m))
for m in (0.5,0.75,1.5,2.0): rows.append(run(f"time window x{m}", mw=m))
rows.append(run("move stop to breakeven after half-way to target", be=True))
rows.append(run("maker fees 0.02% (best case, fills assumed)", fee=0.0002))
rows.append(run("conf>=65% + target x0.75", include=lambda t:(t.get("probability") or 0)>=0.65, mt=0.75))
print(f"{'variant':52}{'trades':>7}{'wins':>5}{'net$':>7}{'vs base':>8}{'95% range (by event)':>24}{'events up/down':>16}")
for r in rows: print(f"{r[0]:52}{r[1]:>7}{r[2]:>5}{r[3]:>7}{r[4]:>8}   [{r[5]:>5},{r[6]:>5}]{r[7]:>9}/{r[8]}")
print("events:",len(events),"trades:",len(T))
json.dump(rows,open("/tmp/claude-0/s/829126457879/scratchpad/whatif/grid.json","w"))
