"""the one opening. settings from FROZEN.md. python3 exam.py"""
from run import *; import time; from scipy.stats import t as Tt
P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); TR={m:P[m] for m in P if S[m]=='A' and len(P[m][:'2016'])>500}; UN={m:P[m] for m in P if S[m]=='B'}
SET={'a POLICY':dict(pull=np.inf),'b BAYES':{},'c SELECT':dict(z=1.64),'d SPECIALISTS':dict(eta=4.,etac=12.),'e STATE':dict(pull=np.inf),'f META':dict(a=0.,b=0.)}
SIDE=[('a POLICY',dict(pull=1.)),('e STATE',dict(pull=.1)),('f META',dict(a=.005,b=1/750)),('c SELECT',dict(z=0)),('c SELECT',dict(z=1)),('c SELECT',dict(z=2.33))]
SP=T('2016-12-31'); SB=T('2018-12-31'); A,Z=T('2017'),T('2025-07-01'); pv=lambda s:1-Tt.cdf(s.mean()/(s.std()/len(s)**.5),len(s)-1) if s.std()>0 else 1.
def holm(p):
    o=np.argsort(p); q=np.zeros(len(p)); r=0
    for i,j in enumerate(o): r=max(r,min(1,p[j]*(len(p)-i))); q[j]=r
    return q
def mint(Ln,learn,dbl=1.):
    """Bitcoin 2019 on, gold 2017 on, MINT half each: account points at own swing"""
    O={}
    for a,sp,st,ppy in(('btc',SB,T('2019'),365),('gold',SP,A,252)):
        D=M[a]; H=Ln.path(D,sp,learn); G,I=score(D,H,st,Z,ppy,dbl,k=D.k.iloc[0]); g=G; O[a]=(2*g.gain,2*g.still,2*g.small,I)
    return O
se=lambda s:f'{s.mean():+.2f} ({s.std()/len(s)**.5:.2f})'
def one(nm,sett,full=True):
    L=Learner(nm,TR,K,sett); t=time.time(); R,I,HS_=panel(L,UN,K,SP,A,Z); g=summ(R); bk,bl,be=book(UN,K,HS_,A,Z); st=summ(R,'still'); sm=summ(R,'small'); R0,I0,_=panel(L,UN,K,SP,A,Z,learn=False); g0=summ(R0); tw=(g[2]-g0[2]); R2,_,_=panel(L,UN,K,SP,A,Z,dbl=2.); g2=summ(R2)
    B=mint(L,True); B0=mint(L,False); mm=(.5*B['btc'][0].reindex(B['gold'][0].index)+.5*B['gold'][0]).dropna()
    print(f'\n{nm} {sett}\n  UNSEEN gain {se(g[2])} p {pv(g[2]):.3f} kinds {g[3].round(2).to_dict()} | over twin {se(tw)} | over own mix held still {se(st[2])} | over smaller E1 {se(sm[2])} | double cost {se(g2[2])}\n  worst: lowest wealth of design/E1, equal swing {I.low.min():.3f} (5% of markets under {I.low.quantile(.05):.3f}), as run {I.lowraw.min():.3f}; typical fall ratio {I.fall.median():.2f}; size {I["size"].mean():.2f}; markets {len(I)}')
    for a in('btc','gold'): x=B[a]; print(f'  {a} (half alone): gain {se(x[0])} still {se(x[1])} smaller {se(x[2])} over twin {se(x[0]-B0[a][0])} low {x[3]["low"]:.3f} fall {x[3]["fall"]:.2f} size {x[3]["size"]:.2f}')
    print(f'  ONE BOOK of all unseen markets: gain {se(bk)} lowest {bl:.3f} (E1 book reward {be:.2f})'); print(f'  MINT half and half since 2019: {se(mm)}   {time.time()-t:.0f}s',flush=True)
    c=[]; 
    if nm[0] in 'dbf' or full: 
        RC,IC,_=panel(L,C,{m:'coin' for m in C},SB,T('2019'),Z,365); gc=summ(RC); sc=summ(RC,'still'); print(f'  coins {len(IC)}: gain {se(gc[2])} still {se(sc[2])}',flush=True)
    return g,st,tw,mm,L,(R,)
if __name__=='__main__':
    OUT={}; 
    for nm,s in SET.items(): OUT[nm]=one(nm,s)
    p=np.array([pv(OUT[n][0][2]) for n in SET]); print('\nHolm',dict(zip(SET,holm(p).round(3))),'raw',p.round(4))
    print('held-still rival Holm',dict(zip(SET,holm(np.array([pv(OUT[n][1][2]) for n in SET])).round(3))))
    print('\n==== side readings'); 
    for nm,s in SIDE: one(nm,s,False)
    L=OUT['a POLICY'][4]; print('policy t 2016, 2024',L.at(SP)[0].round(2),L.at(T('2024-12-31'))[0].round(2)); print('meta start',OUT['f META'][4].at(SP)); print('cells',{z:len(celltab([(D[:SP],wts(TR,K)[m]) for m,D in TR.items()],z)) for z in(0,1,1.64,2.33)})
    pickle.dump({n:(o[0],o[1],o[2],o[3]) for n,o in OUT.items()},open('/tmp/arch_exam.pkl','wb'))
