from cent import *
X=returns(); live=X.notna(); s=((X**2).ewm(halflife=24,min_periods=24,ignore_na=True).mean()**.5); s=s.where(s>1e-4); mov=((X.abs()>1e-9)&live).astype(float).rolling(12).sum()
c=X.fillna(0).cumsum(); Pp=np.exp(c)
def pos(L): return np.sign(Pp.rolling(2).mean()-Pp.rolling(L).mean()).where((live.rolling(L).sum()==L)&(mov>=9))
ok=None; H={L:pos(L) for L in(6,8,10,12,14)}; ok=H[14].notna(); five=sum(H.values())/5; one=H[10]; u=(X/s.shift(2)).clip(-6,6)
def run(a,b,lab):
    A=(five.where(ok).shift(2)*u)[a:b]; B=(one.where(ok).shift(2)*u)[a:b]; k=[m for m in A if A[m].notna().sum()>=120 and B[m].std()>0]; D=(A[k]/A[k].std()-B[k]/B[k].std())*12**.5*10; g=D.columns.get_level_values(0); blk=(D.index.year-1850)//4; tot=0; inf=0; by={}; G=sorted(set(g))
    for f in G:
        q=D.loc[:,g==f]; S=q.sum(axis=1).groupby(blk).sum(); N=q.notna().sum(axis=1).groupby(blk).sum(); m=S.sum()/N.sum(); e=(S-m*N)/N.sum(); by[f]=(round(m,2),round(float((e**2).sum()**.5),2),int((g==f).sum())); tot+=m/len(G); inf=inf+e/len(G)
    se=float((inf**2).sum()**.5); sr=lambda Z:np.mean([(Z[m].mean()/Z[m].std()*12**.5) for m in k]); print(f'{lab}: {len(k)} markets, five less one {tot:+.3f} ({se:.3f}), t {tot/se:.2f}; groups {by}; reward of one market: one form {sr(B):.3f}, five {sr(A):.3f}; above 0 in {100*np.mean([D[m].mean()>0 for m in k]):.0f}% of markets')
if __name__=='__main__': run('1800-01','1984-12','to 1984 (exam)'); run('1985-01','2025-06','1985 on'); run('1800-01','2025-06','all')
