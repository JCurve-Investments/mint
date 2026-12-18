import json,random,statistics as S,collections
R=json.load(open("/tmp/claude-0/s/829126457879/scratchpad/audit_rows.json"))
rng=random.Random(11)
def test(rows,h,n=2000):
    rows=[r for r in rows if r["mv"].get(h) is not None]
    if len(rows)<20: return None
    byA=collections.defaultdict(list)
    for i,r in enumerate(rows): byA[r["asset"]].append(i)
    sides=[r["side"] for r in rows]; mv=[r["mv"][h] for r in rows]
    def stat(sd): 
        v=[sd[i]*mv[i] for i in range(len(rows))]; return sum(x>0 for x in v)/len(v), S.mean(v)
    obs=stat(sides); nh,nm=[],[]
    for _ in range(n):
        sd=sides[:]
        for a,idx in byA.items():
            pool=[sides[i] for i in idx]; rng.shuffle(pool)
            for i,s in zip(idx,pool): sd[i]=s
        a,b=stat(sd); nh.append(a); nm.append(b)
    ph=sum(x>=obs[0] for x in nh)/n; pm=sum(x>=obs[1] for x in nm)/n
    return len(rows),obs[0],S.mean(nh),ph,obs[1],S.mean(nm),pm
def show(name,rows):
    print(f"\n{name}")
    for h in ("h5","h10","d1","d2","d7"):
        t=test(rows,h)
        if t: print(f"  {h:3s} n={t[0]:3d} hit={t[1]:.0%} (chance given its own mix/drift {t[2]:.0%}, p={t[3]:.2f}) | mean signed move {t[4]:+.2f}% (chance {t[5]:+.2f}%, p={t[6]:.2f})")
show("ALL live forecasts (shuffle directions within asset)",R)
show("Bitcoin only",[r for r in R if r["asset"]=="Bitcoin"])
show("Gold only",[r for r in R if r["asset"]=="Gold"])
show("ALERTED only (what the paper engine can trade)",[r for r in R if r["state"]=="alerted"])
show("LLM confidence = high",[r for r in R if r["conf"]=="high"])
show("LLM confidence = low",[r for r in R if r["conf"]=="low"])
show("stated probability >= 0.65",[r for r in R if (r["prob"] or 0)>=0.65])
show("stated probability < 0.50",[r for r in R if (r["prob"] or 0)<0.50])
show("delay <= 2h",[r for r in R if r["delay"] is not None and r["delay"]<=2])
show("delay > 2h",[r for r in R if r["delay"] is not None and r["delay"]>2])
