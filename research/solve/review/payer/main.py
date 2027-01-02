from sim2 import *;import sys,time
plan=float(sys.argv[1]);tag=sys.argv[2];kw=dict(own={},harsh=dict(ff=1,bd=(.9,.9)))[tag];r=rec();rows=[]
def redraw(r,seed):
    g=np.random.default_rng(seed);n=len(r.b);L=120;s=g.integers(0,n-L,n//L+1);i=(s[:,None]+np.arange(L)).ravel()[:n]
    class Q:pass
    q=Q();q.b,q.g,q.h=(getattr(r,k).iloc[i].reset_index(drop=True) for k in'bgh');q.hm_b=q.h.clip(0,1).mean();q.hm_g=r.hm_g;return q
jobs=[(s,L,0) for s in(1,2,3,4) for L in(45,180,400)]+[(7,180,k) for k in range(1,7)]
t=time.time()
for s,L,k in jobs:
    w=W(plan,seed=s+10*k,L=L,rec=redraw(r,k) if k else r,**kw);o=dict(plan=plan,world=tag,seed=s,L=L,redraw=k);f=w.size('bg');dr=f[:2]/f[:2].sum()
    for u in('bg','bgd','fd','fdr','bgr','bgdr'):
        for key,c in((0,'med'),(1,'mean')):
            q=w.size(u,key=key);a=w.vs(q)[2*key:2*key+2];o[f'{u}_{c}_fall'],o[f'{u}_{c}_yr']=a
            if u in('bgd','bgdr'): a=w.vs(q,dr)[2*key:2*key+2];o[f'{u}|bg_{c}_fall'],o[f'{u}|bg_{c}_yr']=a
            o[f'{u}_{c}_money']=w.money(q)
    a=w.vs([.16,.5,.2]);o.update(zip(('stated_med_fall','stated_med_yr','stated_mean_fall','stated_mean_yr'),a));rows.append(o)
d=pd.DataFrame(rows);d.to_csv(f'out_main_{tag}_{int(plan*100)}.csv',index=False)
A,B=d[d.redraw==0],d[d.redraw>0]
print('##',plan,tag,round(time.time()-t))
for u in('bg','bgd','stated','bgd|bg','fd','fdr','bgr','bgdr','bgdr|bg'):
    print(u.ljust(8),' '.join(f"{c} {m}: {A[f'{u}_{c}_{m}'].mean():.1f} (sd {A[f'{u}_{c}_{m}'].std():.1f}; redraw {B[f'{u}_{c}_{m}'].min():.1f}..{B[f'{u}_{c}_{m}'].max():.1f})" for c in('med','mean') for m in('fall','yr')),f"money {A[f'{u}_med_money'].mean():.2f}" if f'{u}_med_money' in A else '',flush=True)
