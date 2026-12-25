# are P9's good and bad days the coin crash days? fills a day against result; and the drift over the years
from p9x import *
X=load(CONF+NEW); Y=fills(X); Y=Y[np.isfinite(Y.net)]; g=Y.groupby("day").net.agg(["size","mean"]); O={}
for a,b in ((1,5),(5,20),(20,60),(60,9999)): k=g[(g["size"]>=a)&(g["size"]<b)]; O[f"days with {a} to {b-1} fills: days, fills, mean of a fill"]=[len(k),int(k["size"].sum()),round(float((k["size"]*k["mean"]).sum()/k["size"].sum()),2)]
Z=Y[Y.m>="2023"]; g=Z.groupby("day").net.agg(["size","mean"])
for a,b in ((1,5),(5,20),(20,60),(60,9999)): k=g[(g["size"]>=a)&(g["size"]<b)]; O[f"since 2023, days with {a} to {b-1} fills"]=[len(k),int(k["size"].sum()),round(float((k["size"]*k["mean"]).sum()/k["size"].sum()),2)]
O["how old may the price be: order from the last minute / one minute older, confirm months"]=[cl(fills(X[X.m.isin(CONF)])),cl(fills(X[X.m.isin(CONF)],old=True))]
json.dump(O,open("../out/p9_days.json","w"),indent=1); [print(k,v) for k,v in O.items()]
