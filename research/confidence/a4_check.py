"""Why A4 looked good: is the link there on days with such a story, or only on days without one?"""
import sys; sys.path.insert(0,'.'); from parth import *
d,_=fr(); d["raw"]=np.sign(d.fresh); O={}
print("raw sign", parta.both(d,"raw")["y5"]); z=d[(d.fresh==0)]; print("only days with NO such story", parta.both(z,"fresh_z")["y5"])
d["rawv"]=d.fresh; print("raw value", parta.both(d,"rawv")["y5"])
for n,m in((60,20),(180,60),(365,90)): d["q"]=zt(d.fresh,n,m); print(n,parta.both(d,"q")["y5"])
k=(d.on>0)&(d.fresh!=0)&d.fresh.notna()&d.y5.notna(); X=d[parta.CT]; m=(d.on>0)&d.fresh.notna()&d.y5.notna()&X.notna().all(axis=1); y=pd.Series(clean_rank(d.y5[m].values,X[m].values),d.index[m]); print({s:(int((d.raw[m]==s).sum()),round(float(y[d.raw[m]==s].mean()),3)) for s in(-1,0,1)})
