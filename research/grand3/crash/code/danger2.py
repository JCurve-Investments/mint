"""Named crashes for base, A, B, C: result, worst fall at minute marks, money in use; worst fills; gate lead time."""
from port import *
from confirm import load_,leg,FORMS,base,low
import warnings;warnings.filterwarnings('ignore')
N=['2020-03-12','2020-03-13','2021-05-19','2021-09-07','2021-12-04','2022-05-09','2022-05-11','2022-05-12','2022-06-13','2022-06-18','2022-11-08','2022-11-09','2024-01-03','2024-04-12','2024-04-13','2024-08-05','2024-12-09','2025-02-03'];O={}
for k in 'bc':
    D={d:load_(k,d) for d in(.08,.12,.16)}
    for f,legs in FORMS.items():
        F=base(D[.08]) if f=='base' else [leg(D[d],e,w,cp_) for d,e,w,cp_ in legs];row=[]
        for x in N:
            G=[]
            for r,w,y,y2,J,cp in F:
                q=(pd.to_datetime(r.ts,unit='ms').dt.strftime('%Y-%m-%d')==x).values
                if q.any(): G.append((r[q],w,y[q],y2[q],J[q],cp[q]))
            if G: s=100*sum(g[1]*g[2].sum() for g in G);v=low(G);n=sum(len(g[0]) for g in G);row.append(f'{x} {n} {s:.2f}/{v:.2f}');O[f'{k} {f} {x}']=[n,s,v]
        print(k,f,'fills result/worst minute fall:',' | '.join(row))
        A=pd.concat([g[0][['sym','ts']].assign(y=100*g[2],w=g[1],low=100*np.nanmin(g[5],1),age=g[0].age.values) for g in F]);z=A.nsmallest(5,'y');print('   worst fills',[(a,str(pd.to_datetime(t,unit='ms'))[:16],round(y,1)) for a,t,y in zip(z.sym,z.ts,z.y)],'| fills within 1, 5, 15 min of the gate opening',[round((A.age<=v).mean(),2) for v in(1,5,15)],'| LUNA/UST/FTT',{s:(int((A.sym==s).sum()),round(A.y[A.sym==s].sum(),1)) for s in('LUNAUSDT','USTUSDT','FTTUSDT')});O[f'{k} {f} worst']=low(F)
        e=np.r_[A.ts,A.ts+1];T=pd.DataFrame(dict(ts=np.concatenate([g[0].ts.values for g in F]+[g[0].ts.values+g[4]*60000 for g in F]),w=np.concatenate([np.full(len(g[0]),g[1]) for g in F]+[np.full(len(g[0]),-g[1]) for g in F]))).sort_values('ts');u=T.w.cumsum().values;dt=np.diff(T.ts.values,append=T.ts.values[-1]);yrs=(7.5 if k=='b' else 4.92);print('   average money at work % of account',round(100*(u*dt).sum()/(yrs*365.25*86400000),4),'share of time above 5%',round((dt[u>.05]).sum()/(yrs*365.25*86400000),5),'peak',round(100*u.max(),1))
json.dump(O,open(O3+'danger2.json','w'),indent=1,default=float)
