from runs import *
import openpyxl; from openpyxl.styles import Font,Alignment,PatternFill; from openpyxl.utils import get_column_letter
OUT="/tmp/audit/main/out"; os=__import__("os"); os.makedirs(OUT,exist_ok=True); N={}
def g(s,**k): c=k.pop("c",AUD); car=k.pop("carry",s==BEST or s.startswith("Version")); return ledger(STRAT[s],c=c,carry=car,orders=False,**k)["stats"]
def m(s,**k): v=[g(s,seed=q,**k)["cagr"] for q in range(16)]; return [float(np.mean(v)),min(v),max(v)]
for s in STRAT:
    allx=lambda k:AUD|dict(ghold=.004*k,setup=.0027*k,upkeep=.01*k)
    N[s]=dict(base=g(s),no_book=g(s,carry=False),with_book=g(s,carry=True),double=g(s,mult=2.),triple=g(s,mult=3.),all_double=g(s,mult=2.,c=allx(2)),all_triple=g(s,mult=3.,c=allx(3)),rough=m(s,slipmult=2.,delay=1,miss=.1),rough2=m(s,mult=2.,slipmult=2.,delay=1,miss=.1),rough3=m(s,mult=3.,slipmult=2.,delay=1,miss=.1),india=g(s,c=SET["B"]),india_nobook=g(s,c=SET["B"],carry=False),pess=g(s,c=SET["C"]),glob=g(s,c=SET["A"]),nocost=g(s,mult=0.),gross=g(s,mult=0.,c=dict(f_long=0,f_short=0,upkeep=0,tb=0)))
TX=pickle.load(open("tax.pkl","rb")); 
for s in STRAT: N[s]["tax"]={f"{c}|{k}":[float(x) for x in TX[c,s,k][:4]] for c in ("published charges","India costs") for k in ("S1","S1net","S2")}
json.dump(N,open(f"{OUT}/numbers.json","w"),indent=1,default=float)
for s,v in N.items(): print(s,{k:(round(x["cagr"],1) if isinstance(x,dict) and "cagr" in x else [round(z,1) for z in x] if isinstance(x,list) else "") for k,x in v.items()})
