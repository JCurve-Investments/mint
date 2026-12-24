"""Extra attacks, none registered: longer order delay, no early exit, days the old study never traded, crash episodes, taker share, fills with real volume only."""
from report import *
O={};old_d=set()
for f in sorted(os.listdir(RUN+'rep')): x=pd.read_parquet(RUN+'rep/'+f);x=x[(x.lag==0)&(x.depth==.08)];old_d|=set(day(x.ts))
f=RUN+'stress.parquet'
if not os.path.exists(f):
    R=[]
    for k in 'ab':
        for m in sorted(UU[k]):
            if not UU[k][m] or not os.path.exists(DD+f'{k}_{m}.npy'): continue
            q=pd.read_parquet(RUN+f'fills/{k}_{m}.parquet')
            S,Z,t0,a,b=load(k,m);has=m>='2020-02';C,bo,bc=old(m) if has else(None,)*3;br=breadth(C if k=='a' else Z[:,:,3]);a+=1440*(not os.path.exists(DD+f'{k}_{pm(m,-1)}.npy'))
            if np.nanmax(br)<.25: continue
            for n,lag,kw in(('delay 3 min',3,{}),('delay 5 min',5,{}),('no early exit',1,dict(half=False)),('out after 1 h',1,dict(half=False,H=60)),('6% below',1,dict(depth=.06)),('10% below',1,dict(depth=.10)),('no gate',1,dict(gate=False))):
                r=fills(S,Z,t0,a,b,br,lag,**kw)
                if r is None: continue
                t=np.minimum(r.t.values+1,Z.shape[1]-1);r['btc']=bo[r.x.values]/bo[t]-1 if has else np.nan;r['v']=n;r['k']=k;r['nset']=len(S);R.append(r)
    pd.concat(R,ignore_index=True).to_parquet(f)
R=pd.read_parquet(f);R['w']=.10/np.maximum(100,R.nset)
for k,s in(('a','2021-01-01'),('b','2018-01-01')):
    r=get(k);r=r[r.lag==1].reset_index(drop=True);x=net(r,k);r['v']=x
    print('\n',k,'first-look rule');q=r[r.g==0];O[k+' resting fills only']=st(ser(q,q.v),s,txt='resting fills only (share %.2f)'%(len(q)/len(r)));q=r[r.g==1];O[k+' taker fills']=st(ser(q,q.v),s,txt='already below at placement');q=r[~r.d.isin(old_d)];O[k+' new days']=st(ser(q,q.v),s,txt='only days without any fill in the old study');q=r[(r.qv>=20000)];O[k+' qv20k']=st(ser(q,q.v),s,txt='fill minute traded over $20,000')
    if k=='b': q=r[~r.d.isin(old_d)&(r.m>='2020-02')];O['b new days 2020']=st(ser(q,q.v),'2020-02-01',txt='  the same, from February 2020')
    for c in(.01,.02): O[f'{k} extra {c}']=st(ser(r,r.v-c),s,txt=f'{100*c:.0f}% worse price on every fill')
    d=np.sort(r.d.unique());ep=np.cumsum(np.r_[True,np.diff(d)>np.timedelta64(3,'D')]);e=(r.w*r.v).groupby(r.d.map(dict(zip(d,ep)))).sum();rng=np.random.default_rng(1);z=np.array([(e*rng.choice([-1,1],len(e))).sum() for _ in range(20000)]);print('   crash episodes',len(e),'share positive',round((e>0).mean(),2),'sign-flip p',(z>=e.sum()).mean(),'largest episode share',round(e.max()/e.sum(),2));O[k+' episodes']=dict(n=len(e),pos=float((e>0).mean()),p=float((z>=e.sum()).mean()),top=float(e.max()/e.sum()))
    if k=='b': y=r[r.m<'2020-02'];print('   2018 to January 2020: fills',len(y),'mean % a fill',round(100*y.v.mean(),2),'episodes',y.d.map(dict(zip(d,ep))).nunique(),'by day mean %',round(100*y.groupby('d').v.mean().mean(),2),'se',round(100*y.groupby('d').v.mean().std()/y.d.nunique()**.5,2),'taker share',y.g.mean(),'median $ minute',y.qv.median());print('   by year mean % a fill',(100*r.groupby(r.d.dt.year).v.mean()).round(2).to_dict(),'fills',r.groupby(r.d.dt.year).size().to_dict())
    else: print('   by year mean % a fill',(100*r.groupby(r.d.dt.year).v.mean()).round(2).to_dict(),'fills',r.groupby(r.d.dt.year).size().to_dict())
    print('   $ in fill minute: lowest tenth, median',r.qv.quantile([.1,.5]).round(0).tolist())
    for n in R.v.unique(): q=R[(R.v==n)&(R.k==k)].reset_index(drop=True);O[f'{k} {n}']=st(ser(q,net(q,k)),s,txt=n+f' ({len(q)} fills)')
json.dump(O,open(OUT+'stress.json','w'),indent=1,default=float)
