from qx import *
T=json.load(open(f"{W}/timing_open.json")); print({k:v["markets"] for k,v in T["TM-BTC1M|1|all"]["by_class"].items()}, T["TM-BTC1M|1|all"]["markets"])
for w in ("open","reserve"):
    P=panels(("shares","index","raw","money"),w); print(w,{k:len(v) for k,v in P.items()}, [m for m in P["index"]][:60] if w=="open" else "", list(P["raw"]), list(P["money"]))
from income import *; print(len(rawall()), sorted(rawall()), len(miners()), sorted(miners()))
