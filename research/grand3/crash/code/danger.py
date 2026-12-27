"""Named crashes, minute paths, full book without rebound, fills together, venue failure. Forms: old (100 orders of .1%, not strict) and slots (.5% to the 20 nearest, strict 10%)."""
from port import *
from strict import prep,book
O={};N=['2020-03-12','2020-03-13','2021-05-19','2022-05-09','2022-05-11','2022-05-12','2022-06-13','2022-06-18','2022-11-08','2022-11-09','2024-04-12','2024-04-13','2024-08-05','2024-12-09','2025-02-03']
def path(r,w,y,J,cp):
    """account in minute marks: total gain so far including open positions at closes"""
    t0=r.ts.min()//60000;T=int(r.ts.max()//60000-t0+260);cur=np.zeros(T);ex=np.zeros(T);t=(r.ts.values//60000-t0).astype(int);yy=np.asarray(y)
    for i in range(len(r)): j=int(J[i]);cur[t[i]:t[i]+j]+=w*cp[i,:j];cur[t[i]+j:]+=w*yy[i];ex[t[i]:t[i]+j]+=w
    pk=np.maximum.accumulate(np.maximum(cur,0));return 100*(cur-pk).min(),100*cur.min(),100*ex.max(),100*cur[-1]
for k in 'bo':
    r=prep(k);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=cost(r,k);J,px=exit_rule(cp,op,brp,ref);J2,px2=exit_rule(cp,op,brp,ref,frac=1.);F={}
    F['old']=(np.ones(len(r),bool),.001,np.asarray(px-c),J);F['slots half']=(book(r,r.ts.values+J*60000,.005),.005,np.asarray(px-c),J);F['slots full']=(book(r,r.ts.values+J2*60000,.005),.005,np.asarray(px2-c),J2);d=pd.to_datetime(r.ts,unit='ms').dt.strftime('%Y-%m-%d');lo=np.nanmin(cp,1)
    for n,(z,w,y,j) in F.items():
        print(f'\n{k} {n}: day | fills, sum % of account, worst minute fall, peak money %')
        W=[]
        for m in sorted(r.m.unique()):
            q=(z&(r.m==m)).values
            if q.sum(): p=path(r[q],w,y[q],j[q],cp[q]);W.append((round(p[0],2),m,round(p[2],1)))
        for x in N:
            q=z&(d==x).values
            if q.sum(): p=path(r[q],w,y[q],j[q],cp[q]);print(f'   {x} {q.sum():4d} {100*w*y[q].sum():6.2f} {p[0]:6.2f} {p[2]:5.1f}');O[f'{k} {n} {x}']=dict(fills=int(q.sum()),sum=100*w*y[q].sum(),worst=p[0],peak=p[2])
        print('   worst months at minute marks',sorted(W)[:5]);O[f'{k} {n} worst months']=sorted(W)[:8];wd=ser(r.ts[z],w*y[z]);print('   worst days',(100*wd).nsmallest(4).round(2).to_dict())
        # all coins filled in the same minute: how much lower do they go together, and when nothing rebounds
        g=pd.DataFrame(dict(t=r.ts[z],lo=lo[z],e240=cp[z][:,240]));a=g.groupby('t').agg(n=('lo','size'),lo=('lo','mean'),e=('e240','mean'));b=a[a.n>=10];print(f'   minutes with 10 or more fills {len(b)}; average lowest mark in 4 hours {100*b.lo.mean():.1f}%, worst such minute {100*b.lo.min():.1f}%; four-hour result worst {100*b.e.min():.1f}%')
        O[f'{k} {n} together']=dict(minutes=len(b),avg_low=100*b.lo.mean(),worst_low=100*b.lo.min(),worst_4h=100*b.e.min())
        # share of variance shared inside a day
        q=pd.DataFrame(dict(d=r.d[z],y=y[z]));g=q.groupby('d').y;ns=g.size();mb=((g.mean()-q.y.mean())**2*ns).sum()/(len(ns)-1);mw=((q.y-g.transform('mean'))**2).sum()/(len(q)-len(ns));n0=(len(q)-(ns**2).sum()/len(q))/(len(ns)-1);icc=(mb-mw)/(mb+(n0-1)*mw);print(f'   link between fills of one day {icc:.2f}; {len(q)} fills on {len(ns)} days count like {(ns/(1+(ns-1)*max(icc,0))).sum():.0f} separate ones');O[f'{k} {n} icc']=icc
        s=ser(r.ts[z],w*y[z]);O[f'{k} {n} stats']=st(s)
        for a,b,l in(('2018-01','2018-12','2018 decline'),('2021-12','2022-06','December 2021 to June 2022'),('2022-11','2022-12','FTX')): x=s[a:b];print(f'   {l}: {100*x.sum():.2f} points, days with fills {(x!=0).sum()}')
json.dump(O,open(O3+'danger.json','w'),indent=1,default=float)
