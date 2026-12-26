import sys; from sim import *
def table(R):
    for D in (60,10,5,2,1): print("delay",D,cl(fills(R,D=D)))
    z=fills(R,D=2)
    for q,g in z.groupby("q"): print("  ",q,cl(g))
    for d in (.07,.1,.15): print("d",d,cl(fills(R,d=d,D=2)))
    for n,x in (("dn10",.005),("dn10",.01),("dn10",.02),("dn60",.01),("dn60",.02),("dn60",.04),("bdn60",.005),("bdn60",.002)): print("out when",n,"fell",x,cl(fills(R,D=2,keep=R[n]>-x)))
    print("exit later in busy: 60,300,900,3600",[round(100*(z[c]/z.bid-1).mean()-COST,2) for c in ("c60","c300","c900","c3600")],"mid at 2s",round(100*(z.c2/z.bid-1).mean()-COST,2)); print("thin pair after 60,600",[round(100*(z[c]/z.bid-1).mean()-.3,2) for c in("thin60","thin600")])
if __name__=="__main__": R=load(sys.argv[1:]); print(len(R)); table(R)
