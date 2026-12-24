from runs import *
for s in STRAT:
    car=s.startswith("Version") or s==BEST; a=ledger(STRAT[s],c=AUD,carry=car,orders=False); b=ledger(STRAT[s],c=AUD,carry=car,mult=0.,orders=False); g=pickle.load(open("runs.pkl","rb"))[("gross",),s]
    f=ledger(STRAT[s],c=AUD|dict(f_long=0,f_short=0,upkeep=0,ghold=0,setup=0,tb=0),mult=0.,orders=False,carry=car)
    y=a["years"]; print(s,"gross %.1f | trading cost %.2f | all else %.2f | net %.1f | orders/yr rule %.0f all %.0f"%(f["stats"]["cagr"],b["stats"]["cagr"]-a["stats"]["cagr"],f["stats"]["cagr"]-b["stats"]["cagr"],a["stats"]["cagr"],sum(v["rule"] for v in a["items"].values())/y,sum(v["rule"]+v["reb"] for v in a["items"].values())/y))
