import sys, json; sys.path.insert(0, "/home/user/w/r/research/grand/review2"); from engine import *
W0 = btc_hold(); W2 = btc_hold(ma=200); g = gold_hold(); tb = tbill(); X = income_data(); I, D = income(X, detail=True)
A = mint(W0, g); B = mint(W2, g); I = I.reindex(DAYS).fillna(tb); q = lambda s: s["2020":]
S = dict(mint=q(A), mint200=q(B), mint60=mix(q(A), q(tb)), cand=mix(q(B), q(I)), income=q(I))
out = {k: line(v) for k, v in S.items()}; out["gain"] = gain(S["cand"], S["mint60"], tb, "2020"); out["gain22"] = gain(S["cand"], S["mint60"], tb, "2022")
print(json.dumps(out, indent=0, default=float).replace("\n", " ").replace("},", "},\n")); print(D["2020":].groupby(D["2020":].index.year).agg({"basis":"sum","funding":"sum","cost":"sum","bills":"sum","n":"mean","gross":["mean","max"]}).round(4).to_string())
Y = mint(W0, g, parts=True)["2020":]; print((Y.groupby(Y.index.year).sum()*100).round(2).to_string())
json.dump(out, open("/home/user/w/run/review2/first.json", "w"), default=float); pd.DataFrame(S).to_csv("/home/user/w/run/review2/first.csv")
