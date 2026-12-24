import sys;sys.path.insert(0,"/home/user/mint/research/dd/teams/lab")
from lab import *;import cands
M=real();c=rf(M);b=account(M,mint(M));eps=[(e["start"],e["bottom"],e["fall"]) for e in json.load(open("/home/user/mint/research/dd/phase1/episodes.json"))["episodes"]];eps=sorted(eps,key=lambda e:-e[2])[:5]
def pf(kind,p,ppy,v=None,name=None):
    s=pd.Series(p);sg,sz=panel_base(p,ppy,kind);return sg,sz
v=json.load(open(cands.HL+"/learned.json"))["best"];P=panel()
def trim(p,ppy,kind,cut):
    s=pd.Series(p);k=30 if kind=="coin" else 21;vo=np.maximum(ewsd(s.pct_change().values),1e-6);z=np.log(s/s.shift(k)).values/(vo*k**.5);return 1-cut*np.clip((np.nan_to_num(z)-1.5)/1.5,0,1)
def ens(p,kind,looks,av):
    s=pd.Series(p);return np.mean([(s>s.shift(k)).values.astype(float) for k in looks],0) if kind=="coin" else np.mean([(s.rolling(a).mean()>s.rolling(q).mean()).values.astype(float) for a,q in av],0)
PF=dict(NOBRAKE=lambda p,y,k:dict(want=np.prod(panel_base(p,y,k),0),brake=(.15,1.)),ENSEMBLE=lambda p,y,k:ens(p,k,(20,30,45),((28,112),(35,140),(42,168)))*panel_base(p,y,k)[1],STRETCH=lambda p,y,k:np.prod(panel_base(p,y,k),0)*trim(p,y,k,.5))
for n,fn in cands.CANDS.items():
    r=full(fn);x=account(M,fn(M));r["five_falls"]=[dict(start=s,bottom=e,mint=100*float(np.prod(1+b[s:e])-1),new=100*float(np.prod(1+x[s:e])-1)) for s,e,_ in eps]
    if n in PF:r["panel"]=panel_test(PF[n],P,B=300)
    put("lab","real_"+n,r);f=r["fair"];m=r["metrics"];print(n,"cagr %.1f fall %.1f | rpfgain %+.3f p %.2f eqv %+.2f(%.2f) halves %s eqretfall %s at10 %s kept %.0f | 2x %+.3f late %+.3f"%(m["cagr"],m["maxdd"],f["rpf_gain"],f["p"],f["equal_vol_gain_pts"],f["equal_vol_se"],np.round(f["halves_rpf"],2).tolist(),np.round(f["at_equal_return_fall"],1),np.round(f["at_fall_10"],1),f["kept_best_months"],r["double_cost"]["rpf_gain"],r["late_6h"]["rpf_gain"]),"panel",{k:(round(q["rpf_gain"],3),round(q["se"],3)) for k,q in r.get("panel",{}).items()},[(d["start"][:7],round(d["mint"],1),round(d["new"],1)) for d in r["five_falls"]],flush=True)
