"""Extra: do chart shapes add to the width forecast?"""
from feat import *
d,S,F,Y,cd=build(); hi,lo=cd.rolling(20).max(),cd.rolling(20).min(); F["pos"]=((cd-lo)/(hi-lo)).values; F["nh"]=(cd>=hi).astype(float).values; F["nl"]=(cd<=lo).astype(float).values; F["sq"]=(np.log(np.log(hi/lo)+1e-6)).values-F["ew"]
jn=[S.index(s) for s in NEW]; te=(d>="2021-01-01"); a=forecast(F,Y,d,BASE+["pos","nh","nl","sq"]); b=forecast(F,Y,d,BASE); y=Y["pk"]; e=((y-b)**2-(y-a)**2)[:,jn][te]; w=((y-b)**2)[:,jn][te]; q=np.nanmean(e,1); ix=bidx(len(q),91,1000); g=np.nanmean(q[ix],1); O=dict(error=float(np.nanmean(w)),gain=float(np.nanmean(e)),gain_pct=float(100*np.nanmean(e)/np.nanmean(w)),se_pct=float(100*g.std()/np.nanmean(w)),p=float((g<=0).mean()))
Yr=Y[24][te][:,jn]; f=lambda u,s:(np.nanquantile(Yr/s,1-u)*np.nanmean(s)); A,B=np.exp(.5*a)[te][:,jn],np.exp(.5*b)[te][:,jn]; O|={f"cash saved at {u}":float(1-f(u,A)/f(u,B)) for u in (.001,.01)}; print(clean(O)); save("a3_shapes",O)
