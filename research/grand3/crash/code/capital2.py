from port import *
k=sys.argv[1];r=pd.read_parquet(R3+f'cap_{k}.parquet');p=L(k)[['sym','ts','cp','op','brp','bp']];r=r.merge(p,on=['sym','ts']);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=cost(r,k);_,pf=exit_rule(cp,op,brp,ref,frac=1.);Y=dict(half=r.raw-c,full=pf-c);rng=np.random.default_rng(0);N=np.maximum(100,r.nset)
def expo(q,w,H=None):
    t=np.r_[q.ts,q.tx];v=np.r_[w,-w];o=np.argsort(t,kind='stable');return 100*np.cumsum(v[o]).max()
for n,y in Y.items():
    print('exit',n)
    for lab,key in(('nearest to its order',r.near),('most traded coins',r['rank']),('random',pd.Series(np.ceil(rng.random(len(r))*r.live.values),index=r.index))):
        for top in(100,50,25,12):
            z=key<=top;w=np.full(z.sum(),.10/top if top<100 else .001);show(f'{lab} {top}, {10/top:.2f}% each, net {100*y[z].mean():.2f}, fills {z.sum()}, peak {expo(r[z],w):.1f}%',st(ser(r.ts[z],w*y[z])))
