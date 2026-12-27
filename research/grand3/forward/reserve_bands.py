# compares the two bands on past days (to June 2025) with the forward programs themselves
import importlib.util,sys,json
from datetime import date
def L(p):
    s=importlib.util.spec_from_file_location(p,f"/home/user/w/r/research/grand/{p}/reserve.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
A,B=L("forward_reserve"),L("forward_reserve2");a,z=date(2020,3,1),date(2025,6,30)
D,T=A.data(a,z);out={}
for n,m in(("25%",A),("10%",B)):
    for c in(.0015,.003):
        x=m.walk(D,T,a,z,c);e=pk=1.;w=0.
        for r in x:e*=1+r[1];pk=max(pk,e);w=max(w,1-e/pk)
        f=lambda y0:365*100*sum(r[1]-r[2] for r in x if r[0].year>=y0)/sum(r[0].year>=y0 for r in x)
        out[f"{n} cost {c}"]=dict(extra=round(f(2020),2),since2022=round(f(2022),2),fall=round(100*w,2),margin_hits=[str(r[0]) for r in x if r[4]])
    # smallest margin left on the day's high
print(json.dumps(out,indent=1))
