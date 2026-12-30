from run6 import *
from joblib import load
import worlds as Wd
C=load('/tmp/adv6_C.pkl')
def match(P,E,K,yr,falls):
    """share s of E1 (rest cash) with the same median fall as P"""
    t=np.median(falls(P)); a,b=0.,2.
    for _ in range(22):
        s=(a+b)/2; a,b=(s,b) if np.median(falls([k+s*(e-k) for e,k in zip(E,K)]))<t else (a,s)
    return s,t
def table(R,yr,ids,nm):
    E=[r['E1'] for r in R]; K=[r['cash'] for r in R]; f=lambda X:[fall(x) for x in X]
    for v in 'AB':
        P=[r[v] for r in R]; s,t=match(P,E,K,yr,f); B=[k+s*(e-k) for e,k in zip(E,K)]; d=np.array([lg(p,yr)-lg(b,yr) for p,b in zip(P,B)]); g=pd.Series(d).groupby(ids).mean(); c=np.array([lg(p,yr)-lg(e,yr) for p,e in zip(P,E)]).mean()
        print(f'  {nm:24s} {v}: against full E1 {c:+.2f}; median fall {np.median(f(E)):.1f} -> {t:.1f}, 90% {q(f(E),90):.1f} -> {q(f(P),90):.1f} (smaller E1 {q(f(B),90):.1f}); smaller E1 share {s:.2f}; gain at equal median fall {g.mean():+.2f} ({g.std()/len(g)**.5:.2f})')
for a in('btc','gold'):
    yr=YR[a]; F=[m for m in adv6.WORLDS if (m[0]=='b')==(a=='btc')]; print('\n==',a,'A usual swing; B',dict(btc='no-progress half',gold='five pairs')[a])
    J=[(m,h) for m in F for h in range(40)]; table([C[j] for j in J],yr,[j[1] for j in J],'all 8 hostile')
    for m in F: table([C[m,h] for h in range(40)],yr,list(range(40)),m)
    R=Wd.recipes(a,extra=220); D=list(Wd.dims(a)); ok=[i for i,r in enumerate(R) if r[D.index('shock')]==0 and r[D.index('operation')]==0]; X=[];I=[]
    for i in ok:
        for h in range(4): W=Wd.make(a,R[i],h,1); S=W['S0']; X.append(dict(cash=cash(W)[S:],E1=ret(W),A=ret(W,'A'),B=ret(W,'B'))); I.append(i)
    table(X,yr,I,f'ordinary made-up ({len(ok)} recipes)')
    for nm,W in [('real past',real.btc())] if a=='btc' else [('real past (futures)',real.gold()),('real past (GLD)',real.gld())]:
        s0=400 if a=='btc' else 300; r={v:(cash(W) if v=='cash' else ret(W,'' if v=='E1' else v))[s0:] for v in('cash','E1','A','B')}; T=len(r['cash']); L=int(3*yr); st=range(0,T-L,int(yr/4)); wf=lambda X:[fall(X[0][i:i+L]) for i in st]
        for v in 'AB':
            s,t=match([r[v]],[r['E1']],[r['cash']],yr,wf); b=r['cash']+s*(r['E1']-r['cash']); n=int(yr/4); z=(np.log1p(r[v])-np.log1p(b)); z=100*yr*z[:T//n*n].reshape(-1,n).mean(1); print(f'  {nm:24s} {v}: return {cagr(r["E1"],yr):.1f} -> {cagr(r[v],yr):.1f}; median 3y fall {np.median(wf([r["E1"]])):.1f} -> {t:.1f}; whole fall {fall(r["E1"]):.1f} -> {fall(r[v]):.1f} (smaller E1 {fall(b):.1f}); share {s:.2f}; gain at equal median fall {z.mean():+.2f} ({z.std()/len(z)**.5:.2f})')
