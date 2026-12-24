import json,glob
L="/home/user/mint/research/dd/teams/lab/results/";A={}
for t in ("lab","entry","risk","quant","portfolio"):
    O=json.load(open(L+t+".json"))
    for n,o in O.items():
        if "error" in o: print(t,n,o);continue
        a=o["all ten"];a["harmful_2"]=bool(a["d2_rpf"]<min(-2*a["d2_rpf_se"],-.01) or a["clearly_worse_in_2"]);A[t+":"+n]=o
    json.dump(O,open(L+t+".json","w"),indent=1)
C=[c for c in next(iter(A.values())) if c not in("all ten","seconds")]
print("harmful registered",sum(o["all ten"]["harmful"] for o in A.values()),"second",sum(o["all ten"]["harmful_2"] for o in A.values()),"of",len(A))
print("name".ljust(28),[c[:7] for c in C])
for n,o in sorted(A.items(),key=lambda z:-z[1]["all ten"]["d2_rpf"]):
    print(n.ljust(28),"%+.3f(%.3f) %+.2f %s"%(o["all ten"]["d2_rpf"],o["all ten"]["d2_rpf_se"],o["all ten"]["ev2_pts"],"H" if o["all ten"]["harmful_2"] else "-")," ".join("%+.2f"%o[c]["d2_rpf"]+("*" if abs(o[c]["d2_rpf"])>2*o[c]["d2_rpf_se"] else " ") for c in C))
print()
o=A["lab:PLACEBO"]
for c in C: print(c,"MINT ret %.1f fall med %.1f p95 %.1f worst %.1f worst ret %.1f rpf %.2f"%(o[c]["ret_median"][1],o[c]["fall_median"][1],o[c]["fall_95"][1],o[c]["worst_path_fall"][1],o[c]["worst_path_ret"][1],o[c]["rpf"][1]))
for n in ("lab:LEARNED","entry:SPREAD","entry:SCALE2-RE","entry:LONGSTATE","lab:DDCTL","risk:CONT","risk:MAXVOL"):
    print(n,{c[:6]:[o2["fall_median"],o2["fall_95"],round(o2["better2"],2),round(o2["kept_best_months"])] for c,o2 in A[n].items() if c in C and c[:2] in("0 ","1 ","4 ","5 ","7 ")})
