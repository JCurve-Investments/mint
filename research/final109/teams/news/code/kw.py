import sys;sys.path[:0]=["/tmp/work/news","/home/user/mint/research/resolve153"];from trades import *;import res
r=pd.read_parquet(f"{RAW}/f109_news/ev_true.parquet").sort_values("i").reset_index(drop=True)
for c in("kw","rule","lib"):
    for nm,z0 in(("all",r),("not read",r[r.ai.isna()]),("to 2022",r[r.made<"2023"]),("2023 on",r[r.made>="2023"])):
        o=[]
        for a,z in((0,60),(0,210),(210,1440),(0,1440)):
            q=z0[(z0.i+z+1<N)&(z0[c]!=0)];g=q[c].values*(P[(q.i+z+1).values]/P[(q.i+a+1).values]-1)*100;y=((P[(q.i+z+1).values]/P[(q.i+a+1).values]-1)*100/(q.sigma*((z-a)/1440)**.5)).clip(-6,6);L=b.link(q[c].values,y.values,L=20);o.append(f"{a}-{z}: {L['link']:+.3f} ({L['se']:.3f}) {g.mean():+.3f}%")
        print(c,nm,len(q)," ".join(o))
