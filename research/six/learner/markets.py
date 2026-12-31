"""(b),(c) learners on real markets. python3 markets.py first|exam"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/six/learner']
import pickle,numpy as np,pandas as pd; from mix import *
B,G,C,Y,K=pickle.load(open('/tmp/six_learner.pkl','rb')); FORMS=['A','B','C','P','BET','BET P']
def pools(S,cut=None):
    """mean day return of each share over the OTHER markets, as log gain; five witnesses"""
    P={c:pd.DataFrame({m:x[c] for m,x in S.items()}) for c in ['F','C','H','S','O']}; n=P['F'].notna().sum(axis=1); O={}
    e=P['F']-P['C']; se=e.sum(axis=1); L={c:np.log1p(P[c].fillna(0)) for c in P}; sl={c:L[c].sum(axis=1) for c in P}
    for m,x in S.items():
        d=np.maximum(n.reindex(x.index).values-1,1); ok=(n.reindex(x.index).values>5)[:,None]; q=np.stack([(sl[c].reindex(x.index).values-L[c][m].reindex(x.index).values)/d for c in P],1); O[m]=(5*ok*(q-q[:,:1]),ok[:,0]*(se.reindex(x.index).values-e[m].reindex(x.index).values)/d)
    return O
def play(S,forms=FORMS):
    PO=pools(S) if len(S)>5 else None; O={}
    for m,x in S.items():
        X=x[['F','C','H','S','O']].values.astype(float); X=np.maximum(np.nan_to_num(X),-.95); r={}
        for f in forms:
            if f in('A','B','C'): R,H,low=dict(A=share,B=track,C=floor)[f](X); k=H[:,0]+.5*H[:,3]
            elif f=='P': 
                if PO is None: continue
                R,H,low=pooled(X,PO[m][0]); k=H[:,0]+.5*H[:,3]
            else:
                if f=='BET P' and PO is None: continue
                R,k,low=bet(X,PO[m][1] if f=='BET P' else None); H=None
            r[f]=(R,H,k,low)
        O[m]=(x.index,X,r)
    return O
def score(O,keep,a,b,ppy,block):
    """gain at equal swing against F, against FIX (own average weights in the scored days held still), SMALL = F smaller to the same worst fall; means over markets by block"""
    rows=[]
    for m,(ix,X,r) in O.items():
        if not keep(m): continue
        s=(ix>=a)&(ix<b)
        if s.sum()<ppy: continue
        q=ix[s].to_period(block).start_time.astype(str) if block!='2Q' else (ix[s].year.astype(str)+np.where(ix[s].month<7,'a','b')); F=X[s,0]-X[s,1]; ir=X[s,1]; g=[.1*i for i in range(1,13)]; ff=[dd(ir+z*F) for z in g]
        for f,(R,H,k,low) in r.items():
            x=R[s]-ir; fx=(X[s]*H[s].mean(0)).sum(axis=1)-ir if H is not None else k[s].mean()*F; u=F.std()/max(x.std(),1e-9); uf=F.std()/max(fx.std(),1e-9); z=np.interp(dd(R[s]),ff,g); hd=X[s]@START-ir; uh=F.std()/max(hd.std(),1e-9)
            D=pd.DataFrame(dict(q=q,gain=u*x-F,fix=u*x-uf*fx,small=x-z*F,held=u*x-uh*hd,plain=x-F)).groupby('q').sum()*100; n=pd.Series(q).value_counts(); D['n']=n; D['m']=m; D['f']=f; D['low']=low; D['k']=k[s].mean(); D['fall']=dd(R[s])/max(dd(X[s,0]),1e-9); rows.append(D[D.n>=.5*n.median()].reset_index())
    return pd.concat(rows)
def dd(r): e=np.cumsum(np.log1p(np.maximum(r,-.95))); return 1-np.exp((e-np.maximum.accumulate(np.maximum(e,0))).min())
def show(T,lab,per):
    for f in T.f.unique():
        t=T[T.f==f]; o=[lab,f,f'markets {t.m.nunique()}, blocks {t.q.nunique()}']
        for c in('gain','held','fix','small','plain'): z=t.groupby('q')[c].mean()*per; o.append(f'{c} {z.mean():+.2f} ({z.std()/max(len(z),2)**.5:.2f})')
        z=t.groupby('q').gain.mean(); o+=[f'years up {int((z>0).sum())}',f'on F {t.k.mean():.2f}',f'low {t.low.min():.3f}',f'fall ratio {t.groupby("m").fall.first().median():.2f}']; print(' | '.join(o))
if __name__=='__main__':
    ph=sys.argv[1]; T=pd.Timestamp; par={m:i%2 for D in(Y,C) for i,m in enumerate(sorted(D))}; rem=0 if ph=='first' else 1; keep=lambda m: par[m]==rem; E=[]
    for n,X in(('Bitcoin half',B),('Gold half',G)):
        if ph=='first': E.append(score(play({n:X}),lambda m:True,T('2006'),T('2025-07-01'),365 if n[0]=='B' else 252,'Y')); show(E[-1],n,1)
    a,b=(T('1900'),T('2010')) if ph=='first' else (T('2010'),T('2025-07-01')); O=play(Y); E.append(score(O,keep,a,b,252,'Y')); show(E[-1],'Yahoo',1)
    for nm,w in(('shares',lambda m:keep(m) and K[m]=='share'),('not shares',lambda m:keep(m) and K[m]!='share')): show(score(O,w,a,b,252,'Y'),nm,1)
    a,b=(T('1900'),T('2023')) if ph=='first' else (T('2023'),T('2025-07-01')); O=play(C); E.append(score(O,keep,a,b,365,'2Q')); show(E[-1],'Coins',2)
