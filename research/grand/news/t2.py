import sys,json;sys.path.insert(0,'/home/user/w/r/research/grand/news');from lib import *;import coins as C
def fwd(P,ev,MKT,H,late=0):
    R=np.log(P).diff();c={s:i for i,s in enumerate(P.columns)};X=R.values;m=np.nan_to_num(MKT.values);cm=np.r_[0,np.cumsum(m)]
    cx=np.vstack([np.zeros(X.shape[1]),np.nancumsum(X,axis=0)]);k=ev.h.values-int(P.index[0])+1+late;e=np.minimum(k+H,len(X))
    j=ev.s.map(c).values;f=(cx[e,j]-cx[k,j])-ev.b.values*(cm[e]-cm[k])
    # a delisted coin keeps its last price; clipped as planned
    return np.sign(ev.z.values)*np.clip(np.expm1(f),-.5,.5)
def prep(ev,P,MKT):
    ev=ev.sort_values('h').reset_index(drop=True);ev['t']=ev.h;ev['lz']=np.log(ev.z.abs());ev['ls']=np.log(ev.sd);ev['sg']=np.sign(ev.z)
    for H in(24,72):ev[f'f{H}']=fwd(P,ev,MKT,H)
    ev['f24l']=fwd(P,ev,MKT,24,1);ev['wk']=(ev.h+72)//168;return ev
def test(ev,half,col='f24',kind='nany',same=('sg',)):
    e=ev[ev.half==half];n=e.nany>0
    if kind=='real':N=e[e.nreal>0]
    elif kind=='talk':N=e[(e.nreal==0)&n]
    else:N=e[n]
    K=e[~n].reset_index(drop=True);m=match(N,K,['lz','ls'],np.array([.3,.4]),90 if 's' not in same else 365,same=same)
    return diff(N,K,m,col,N.wk.values,K.wk.values)
def reg(ev,half,col='f24'):
    e=ev[ev.half==half];q=(e.h//2190).values;D=pd.get_dummies(pd.DataFrame(dict(s=e.s,q=q.astype(str)))).values.astype(float)
    X=np.c_[(e.nany>0).astype(float),e.lz,e.ls,e.sg,D];y=e[col].values;b=np.linalg.lstsq(X,y,rcond=None)[0];u=y-X@b
    XtX=np.linalg.pinv(X.T@X);S=pd.DataFrame(X*u[:,None]).groupby(e.wk.values).sum().values;V=XtX@S.T@S@XtX;return summ(b[0],V[0,0]**.5,int((e.nany>0).sum()))
if __name__=='__main__':
    P=C.panel();HF=C.half(P);y=pd.read_parquet('/tmp/e8/raw/grand_news/coin_tags.parquet')
    if sys.argv[1]=='sim':
        out={0:[],1:[]}
        for seed in range(8):
            r=np.random.default_rng(seed);L=np.log(P);sd=L.diff().std().values;n,k=P.shape
            vol=np.exp(np.cumsum(r.normal(0,.03,(n,1)),0)*.0)*np.exp(.5*np.repeat(r.normal(0,1,(n//24+1,k)),24,0)[:n])
            X=(r.standard_t(4,(n,k))/2**.5*sd*vol*.8+r.normal(0,.006,(n,1)));X[L.isna().values]=np.nan
            for pl in(0,1):
                Q=pd.DataFrame(np.exp(np.where(np.isnan(X),np.nan,np.nancumsum(X,0))),P.index,P.columns)
                ev,M=C.events(Q,3);ev=C.label(ev,y);ev['half']=ev.s.map(HF);ev=ev[ev.h<482400]
                ev=prep(ev,Q,M)
                if pl: ev['f24']+=.012*(ev.nany>0)
                t=test(ev,'untouched');out[pl].append((t['est'],t['se'],t['p']))
        for pl in out:a=np.array(out[pl]);print('planted 1.2%' if pl else 'none',a.mean(0).round(3),'sd of est',a[:,0].std().round(3),'pass',(a[:,2]<.05).mean())
        json.dump({str(k):v for k,v in out.items()},open('sim_t2.json','w'))
    else:
        res={}
        for z in(30,25,20):
            ev=pd.read_parquet(f'/tmp/e8/raw/grand_news/coin_ev{z}.parquet').drop(columns='t');_,M=C.events(P[['ETH','BTC']],99) if 0 else (None,np.log(P).diff().drop(columns='BTC').median(axis=1))
            ev=prep(ev,P,M)
            for h in('untouched','disc'):
                res[f'{h}_z{z}_24h']=test(ev,h);res[f'{h}_z{z}_72h']=test(ev,h,'f72')
                if z==30:
                    for k in('real','talk'):res[f'{h}_{k}_24h']=test(ev,h,'f24',k);res[f'{h}_{k}_72h']=test(ev,h,'f72',k)
                    res[f'{h}_late1h']=test(ev,h,'f24l');res[f'{h}_samecoin']=test(ev,h,same=('sg','s'));res[f'{h}_reg']=reg(ev,h);res[f'{h}_reg72']=reg(ev,h,'f72')
                    e=ev[ev.half==h]
                    for d,nm in((1,'up'),(-1,'down')):res[f'{h}_{nm}']=test(ev[ev.sg==d],h)
        for k,v in res.items():print(k,v)
        json.dump(res,open('t2.json','w'))
