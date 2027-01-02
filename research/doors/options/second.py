from sim2 import *
from scipy import stats as _
import pack
def ov(M,ex,X,parts,crash=(.2,.35),mult=1.):
    R=None
    for legs,L in parts: pack.FORMS['tmp']=legs; m=model(ex,M,'tmp',L,X,crash,mult); R=m if R is None else R+m
    return R
CAND=dict(A=[([(0.,0,1),(1.,1,-1)],365)],B=[([(0.,0,1)],365),([(1.,1,-1)],30)],C=[([(0.,0,1)],365),([(1.,1,-1)],91)])
def go(surf,cands,n,tag,scen=(.2,),R=.26):
    setn(n); M=pickle.load(open(surf,'rb')); ex,sw,_c=base(R); X=sf.state(ex); S=J.share(); ev=np.argwhere(np.random.default_rng(77).random((n,D),dtype=np.float32)<1/3650); rows=[]; En={}
    for c in cands:
        if c=='PUT0': En[c]=eng(M,ex,'PUT0',365,X=X); continue
        m=ov(M,ex,X,CAND[c]); e,H=engine(ex+m.o,m.ohs,t.gap); En[c]=(e,{x:H*(x-m[f'c{x}']) for x in(.2,.35)})
    for p in(.10,.14):
        E=prepare(p,S,ev); bb={q:baseline(E[q]) for q in E}
        for k,(e,l) in En.items():
            for c in scen: q=int(c>0); d=judge(E[q],mat(e,S,sw,l[c] if c else None,ev),bb[q][1],bb[q][0]); rw,s_=stats(e,sw); rows.append(dict(plan=p,form=k,crash=c,R=R,reward=rw,swing=100*s_,loss=100*(l[c].mean() if c else 0),**d)); print({a:(round(float(b),3) if not isinstance(b,str) else b) for a,b in rows[-1].items()},flush=True)
        del E
    r=pd.DataFrame(rows); r.to_csv(HERE+f'out_second_{tag}.csv',index=False); return r
if __name__=='__main__':
    if sys.argv[1]=='choose': r=go('/tmp/optfull/surf_2008.pkl',['PUT0','A','B','C'],2000,'choose'); print(r.groupby('form').score.mean())
    else: go('/tmp/optfull/surf_2017.pkl',[sys.argv[2]],8000,'final_'+sys.argv[2],scen=(0,.2)); go('/tmp/optfull/surf_2017.pkl',[sys.argv[2]],4000,'final37_'+sys.argv[2],R=.37)
