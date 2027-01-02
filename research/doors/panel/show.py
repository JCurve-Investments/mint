import sys,pickle,numpy as np,pandas as pd
from scipy.stats import t as T
R=pickle.load(open(sys.argv[1],'rb')); FAM=('share','fund','futfx','coin'); KEY=list(max((r[3] for r in R),key=len))
def est(k,f,hs=slice(None),fams=FAM):
    """family mean of market-year weighted half-year sums; error from half-years common to all"""
    tot=0.; inf=np.zeros(82); by={}; cnt=len(fams)
    for fm in fams:
        Q=[(f(r[3][k])[hs],r[2][hs]) for r in R if r[1]==fm and k in r[3]]
        if not Q or sum(q[1].sum() for q in Q)==0: 
            cnt-=1; by[fm]=by[fm+'e']=np.nan; continue
        D=np.sum([q[0] for q in Q],0); Y=np.sum([q[1] for q in Q],0); g=D.sum()/Y.sum(); by[fm]=g; e=(D-g*Y)/Y.sum(); tot+=g; z=np.zeros(82); z[hs]=e; inf+=z; by[fm+'e']=(e**2).sum()**.5
    m=int((inf!=0).sum()); tot/=cnt; inf/=cnt; return tot,(inf**2).sum()**.5*(m/(m-1))**.5,by,m
def rnd(k):
    """spread of the same number when only the shift of the sizes is drawn anew (100 draws, one shift for all markets)"""
    Q=np.zeros(100)
    for fm in FAM: q=[(r[3][k]['RR'],r[2].sum()) for r in R if r[1]==fm and k in r[3]]; Q+=np.sum([a*w for a,w in q],0)/sum(w for _,w in q)/len(FAM)
    return Q.std()
p2=lambda t,m:2*T.sf(abs(t),max(m-1,2)); out=[]
if __name__=='__main__':
    for k in KEY:
        sk=lambda d:d['a']-d['r']; g=est(k,sk); n1=est(k,lambda d:d['n1']); n2=est(k,lambda d:d['n2']); c=est(k,lambda d:d['a']-d['b']); rs=rnd(k); g=(g[0],max(g[1],rs))+g[2:]; n1=(n1[0],max(n1[1],rs))+n1[2:]; x=g if k[0]=='P' else n1; h=[est(k,sk if k[0]=='P' else lambda d:d['n1'],s) for s in(slice(0,56),slice(56,82))]
        dd=np.mean([np.mean([r[3][k]['dd'][0]/r[3][k]['dd'][1] for r in R if r[1]==f and k in r[3]]) for f in FAM]); fm='/'.join(f"{x[2][f]:+.2f}({x[2][f+'e']:.2f})" for f in FAM)
        print(f"{k:25s} skill vs random {g[0]:+.3f} ({g[1]:.3f}) [spread of draws {rs:.3f}] | vs without, gross {c[0]:+.3f} ({c[1]:.3f}) net {n1[0]:+.3f} ({n1[1]:.3f}) double {n2[0]:+.3f} ({n2[1]:.3f}) | main: to 2012 {h[0][0]:+.2f} ({h[0][1]:.2f}), 2013 on {h[1][0]:+.2f} ({h[1][1]:.2f}) | share/fund/futfx/coin {fm} | fall ratio {dd:.3f} | p {p2(x[0]/x[1],x[3]):.4f}"); out.append((k,x[0],x[1],p2(x[0]/x[1],x[3]),n1[0],n1[1],n2[0],g[0],g[1]))
    print('\nmark of problem 4: loss of false rises saved at equal swing, %; best ten kept, %')
    for k in('P1 gentler start','P3 200-day halving','P4 brake','S4 half after false start','S1 larger swing','P2 size by swing'):
        F=np.stack([sum(r[3][k]['F']/r[2].sum() for r in R if r[1]==f and k in r[3])/sum(1 for r in R if r[1]==f and k in r[3]) for f in FAM]).mean(0); K=np.mean([np.sum([r[3][k]['K'] for r in R if r[1]==f and k in r[3]],0) for f in FAM],0); g=np.random.default_rng(1); B=[F[:,g.integers(0,82,82)].sum(1) for _ in range(2000)]; s=lambda q,j:100*(1-q[j]/q[0]); d=[s(b,1)-s(b,2) for b in B]; q=F.sum(1)
        rr=np.mean([np.mean([r[3][k]['FR']/r[2].sum() for r in R if r[1]==f and k in r[3]],0) for f in FAM],0); print(f"{k:25s} saved {s(q,1):5.1f} ({np.std([s(b,1) for b in B]):.1f}); random twins {s(q,2):5.1f}, draws {np.quantile(100*(1-rr/q[0]),[.05,.95]).round(1)}; better by {s(q,1)-s(q,2):+.1f} ({np.std(d):.1f}); best ten kept {100*K[1]/K[0]:.0f}, random {100*K[2]/K[0]:.0f}")
    pd.DataFrame(out,columns='k main err p net nete net2 skill skille'.split()).to_csv('out_main_'+('plc' if 'plc' in sys.argv[1] else 'res')+'.csv',index=False)
