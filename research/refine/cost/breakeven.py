import sys; sys.path.insert(0,"/home/user/mint/research/refine/cost")
from p1 import *
M=real(.03); c=mint(M); wb,wg=c["wb"],c["wg"]
for F in (.03,"actual"):
    M=real(F); R=k.ledger(M,wb,wg,"recorded")
    for f in ("kraken80",):
        L=k.ledger(M,wb,wg,k.VARIANTS["best"]|dict(venue=f)); print(F,f,[(w,round(36500*(L.total-R.total)[s:e].mean(),2)) for w,(s,e) in W.items()])
s,e=W["2020"]
for T in (.0264,.04):
  for v in ("binance","broker","kraken40"):
    g=[]
    for F in (0,.10):
        M=real(F); M.ir=np.full(M.n,(T-.0025)/365); g.append(36500*(k.ledger(M,wb,wg,dict(design="B",venue=v)).total-k.ledger(M,wb,wg,dict(design="C")).total)[s:e].mean())
    be=-g[0]/(g[1]-g[0])*.10
    h=[]
    for F in (0,.10):
        M=real(F); M.ir=np.full(M.n,(T-.0025)/365); h.append(36500*(k.ledger(M,wb,wg,dict(design="A",venue=v)).total-k.ledger(M,wb,wg,dict(design="C")).total)[s:e].mean())
    print(T,v,"coins=contracts at",round(100*be,2),"pair=C at",round(100*-h[0]/(h[1]-h[0])*.10,2))
