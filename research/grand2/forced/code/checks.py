"""Engine checks: planted rebound, no rebound, scrambled future."""
from port import *;from sweep import *;import sweep2
from an import HALF
def rule(d,only=None,ex='half4h'):
    B=ctx(d);M=market(d);R=[]
    for i in range(d['n']):
        p=prep(d,i);F=cache(d,i,p,B,M);G=gate(d,i,p,F,M,[('br',.25),('dead',-.4)]);r=fills(d,i,p,B,[('r',1,ex,gated(level(p,'A',.05,1),G))])
        if r is not None: R.append(feats(F,M,p,r).assign(ord=i))
    return pd.concat(R) if R else None
if __name__=='__main__':
    out={}
    for reb in(0,.02):
        rng=np.random.default_rng(7);N,T=60,PRE+43200+POST;x=np.cumsum(rng.normal(0,.0008,(N,T)),1)
        for t0 in rng.choice(np.arange(3000,T-3000,400),60,replace=False):
            for i in rng.choice(N-1,40,replace=False)+1:
                x[i,t0:]-=.03;x[i,t0+6:]-=.065                       # the crowd falls 3%, then 6.5% more
                x[i,t0+7:]+=reb*np.minimum(np.arange(1,T-t0-6),30)/30   # planted rebound from the next minute
        c=np.exp(x)*10;o=np.concatenate([c[:,:1],c[:,:-1]],1);Z=np.stack([o,np.maximum(o,c),np.minimum(o,c),c,np.ones_like(c),.5*np.ones_like(c),o,c,c,c],2).astype('f4')
        r=rule(dict(m='x',S=['BTCUSDT']+[f'c{i}' for i in range(1,N)],n=N,Z=Z,T=43200,t0=0,a=PRE+1440,b=PRE+43200),ex='h1');v=100*(r.late-r.btc);out[f'planted {100*reb:.0f}%']=dict(n=len(r),found=round(v.mean(),2),se=round(v.std()/len(v)**.5,2));print(out)
    d=load('2021-09');a=rule(d);tc=PRE+7*1440+300;rng=np.random.default_rng(1);d['Z'][:,tc:,:]*=np.exp(rng.normal(0,.2,(len(d['S']),1,10))).astype('f4');b=rule(d);f=lambda r:r[r.x<tc-1].drop(columns=['v','ex']).reset_index(drop=True)
    A,B=f(a),f(b);A2,B2=[z[z.x<tc-1] for z in(A,B)];out['future scrambled: fills before the cut']=dict(n=len(A2),same=bool(len(A2)==len(B2) and np.allclose(A2.select_dtypes('number'),B2.select_dtypes('number'),equal_nan=True)));print(out)
    json.dump(out,open(OUT+'checks.json','w'),indent=1)
