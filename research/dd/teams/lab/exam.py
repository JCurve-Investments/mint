import sys;sys.path.insert(0,"/home/user/mint/research/dd/teams/lab")
from lab import *;import cands,learn
v=json.load(open(cands.HL+"/learned.json"))["best"]
print("exam same goal, 60 fresh seeds",learn.goal(v,SEEDS)); print("practice 40",learn.goal(v,range(2000000,2000040)))
# paired gap with errors over seeds
def per(seeds): f=cands.param(v);return np.mean([np.clip(paths(f,c,seeds).d_rpf,-5,5).values for c in learn.CO],0)
for n,s in (("practice first 8",range(2000000,2000008)),("practice 40",range(2000000,2000040)),("exam",SEEDS)):z=per(s);print(n,z.mean().round(3),(z.std()/len(z)**.5).round(3))
z=[]
f={"MINT":mint}|cands.CANDS
for i in range(300):
    M=world("11 no edge",6000000+i);r=rf(M).values;z.append([36500*(account(M,fn(M),mult=0.).values-r).mean() for fn in f.values()])
z=np.array(z);o={n:[z[:,j].mean(),z[:,j].std()/300**.5] for j,n in enumerate(f)};print("zero-cost no edge",clean(o));json.dump(clean(o),open(cands.HL+"/results/no_edge_zero_cost.json","w"))
