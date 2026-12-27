"""Frozen test of forms A, B, C against the equal-spread rule under the same strict 10% money rule. usage: confirm.py c d | b o (rehearsal on spent data)"""
from port import *
from strict import prep,book
from scipy import stats
import warnings;warnings.filterwarnings('ignore')
def load_(k,dep):
    r=prep(k,dep);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=np.asarray(cost(r,k));o={}
    for n,kw in(('half',{}),('full',dict(frac=1.))): J,px=exit_rule(cp,op,brp,ref,**kw);o[n]=(px,r.ts.values+J*60000,J)
    return r,c,o,cp
def leg(D,ex,w,cap):
    r,c,o,cp=D;px,xt,J=o[ex];ww=w if np.isscalar(w) else .10/r.nset.max();z=book(r,xt,ww,cap=cap,key='nears');return r[z],ww,(px-c)[z],(px-2*c)[z],J[z],cp[z]
FORMS={'base':[(.08,'half','n',.10)],'A':[(.08,'half',.005,.10)],'B':[(.12,'half',.01,.10)],'C':[(.08,'full',.005,.05),(.16,'full',.005,.05)]}
def base(D):
    """equal spread: .10 / number of coins of that month"""
    r,c,o,cp=D;px,xt,J=o['half'];R=[]
    for n,g in r.groupby('nset'): i=r.index.get_indexer(g.index);z=book(g,xt[i],.10/n,key='nears');R.append((g[z],.10/n,(px-c)[i][z],(px-2*c)[i][z],J[i][z],cp[i][z]))
    return R
def series(F,start):
    s=sum(ser(r.ts,w*y) for r,w,y,y2,_,_ in F);s2=sum(ser(r.ts,w*y2) for r,w,y,y2,_,_ in F);return s[start:],s2[start:]
def tst(s):
    m=s.groupby(s.index.to_period('M')).sum();t=s.mean()/s.std()*len(s)**.5;tm=m.mean()/m.std()*len(m)**.5;y=len(s)/365.25;return dict(pts=100*s.sum()/y,se=abs(100*s.sum()/y/t),t=t,tm=tm,p=float(max(stats.t.sf(t,len(s)-1),stats.t.sf(tm,len(m)-1))),worst=100*s.min(),no5=100*(s.sum()-s.nlargest(5).sum())/y,years={str(a):round(100*b,2) for a,b in s.groupby(s.index.year).sum().items()})
def low(F):
    """worst fall at minute marks inside a month"""
    W=0
    ms=sorted({m for f in F for m in f[0].m.unique()})
    for m in ms:
        X=[(f[0][(f[0].m==m)],f[1],f[2][(f[0].m==m).values],f[4][(f[0].m==m).values],f[5][(f[0].m==m).values]) for f in F];X=[x for x in X if len(x[0])]
        t0=min(x[0].ts.min() for x in X)//60000;T=int(max(x[0].ts.max() for x in X)//60000-t0+260);cur=np.zeros(T)
        for r,w,y,J,cp in X:
            for i,t in enumerate((r.ts.values//60000-t0).astype(int)): j=int(J[i]);cur[t:t+j]+=w*cp[i,:j];cur[t+j:]+=w*y[i]
        W=min(W,(cur-np.maximum.accumulate(np.maximum(cur,0))).min())
    return 100*W
if __name__=='__main__':
    ks=sys.argv[1:];O={};X={};start=dict(b='2018-01-01',o='2020-02-01',c='2020-08-01',d='2020-08-01')
    for k in ks:
        D={dep:load_(k,dep) for dep in(.08,.12,.16)};print('\n== set',k,{d:len(v[0]) for d,v in D.items()})
        for f,legs in FORMS.items():
            F=base(D[.08]) if f=='base' else [leg(D[dep],ex,w,cap) for dep,ex,w,cap in legs];s,s2=series(F,start[k]);X[k,f]=(s,s2);q=tst(s);n=sum(len(x[0]) for x in F);yy=np.concatenate([x[2] for x in F]);q.update(fills=n,net=100*yy.mean(),win=float((yy>0).mean()),x2=tst(s2)['pts'],minute_fall=low(F),days=int((s!=0).sum()));O[f'{k} {f}']=q
            print(f"{f:5s} fills {n:5d} net {q['net']:.2f}% win {q['win']:.2f} | {q['pts']:.2f} ({q['se']:.2f}) t {q['t']:.1f}/{q['tm']:.1f} p {q['p']:.5f} | double cost {q['x2']:.2f} | worst day {q['worst']:.2f} minute fall {q['minute_fall']:.2f} no5 {q['no5']:.2f} | {q['years']}")
            if f!='base': g=tst(s-X[k,'base'][0]);O[f'{k} {f}-base']=g;print(f"      over base {g['pts']:.2f} ({g['se']:.2f}) t {g['t']:.1f}/{g['tm']:.1f} p {g['p']:.5f}")
    ix=max(start[k] for k in ks);P={}
    print('\n== pooled, equal money in each set, from',ix)
    for f in FORMS:
        s=sum(X[k,f][0][ix:] for k in ks)/len(ks);s2=sum(X[k,f][1][ix:] for k in ks)/len(ks);q=tst(s);q['x2']=tst(s2)['pts'];O['pool '+f]=q
        if f!='base': g=tst(s-sum(X[k,'base'][0][ix:] for k in ks)/len(ks));O[f'pool {f}-base']=g;P[f]=max(q['p'],g['p'])
        print(f"{f:5s} {q['pts']:.2f} ({q['se']:.2f}) p {q['p']:.5f} double cost {q['x2']:.2f} worst {q['worst']:.2f} {q['years']}"+('' if f=='base' else f" | over base {g['pts']:.2f} ({g['se']:.2f}) t {g['t']:.1f}/{g['tm']:.1f} p {g['p']:.5f}"))
    mx=0
    for i,(f,p) in enumerate(sorted(P.items(),key=lambda q:q[1])): mx=max(mx,min(1,p*(3-i)));O[f'pool {f} holm']=mx;print('Holm over three, both conditions',f,round(mx,5))
    json.dump(O,open(O3+'confirm_'+''.join(ks)+'.json','w'),indent=1,default=float)
    pd.DataFrame({f'{k}_{f}':X[k,f][0] for k,f in X}).rename_axis('date').to_csv(O3+'daily_'+''.join(ks)+'.csv',float_format='%.8f')
