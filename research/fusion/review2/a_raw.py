"""Own recomputation of the second hidden exam from the raw pickles; no project code."""
import glob,numpy as np,pandas as pd
from scipy import stats
D=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('/tmp/fu/exam4_final2_*.pkl'))],ignore_index=True)
W=list(dict.fromkeys(D.world)); print(len(D),D.groupby(['world','name']).h.nunique().unique(),'duplicates',D.duplicated(['world','h','name']).sum(),'nan',D[['ret','fall','infall','sw']][~D.name.isin(['Bitcoin','T-bills'])].isna().sum().sum()-0)
piv={m:D.pivot_table(index=['world','h'],columns='name',values=m,sort=True) for m in('ret','fall','infall','sw')}
K=[.25,.4,.55,.7,.85]
def line(x,f,r,concave=False):
    i=np.argsort(f); f=f[i]; r=r[i]
    if concave: return np.polyval(np.polyfit(f,r,3),x)
    return np.interp(x,f,r) if x<=f[-1] else r[-1]+(r[-1]-r[-2])/(f[-1]-f[-2])*(x-f[-1])
AG=dict(median=lambda v:np.median(v,0),mean=lambda v:v.mean(0),p90=lambda v:np.quantile(v,.9,axis=0))
def adv(c,b='X1',m='fall',how='median',sel=None,riv=None,k=1.,cub=False):
    """k: candidate size for a stored name"""
    n=riv or [f'{b}k{int(100*q)}' for q in K]+[b]; o={}
    for w in W:
        R=piv['ret'].loc[w]; F=piv[m].loc[w]; 
        if sel is not None: R=R[sel(R.index)]; F=F[sel(F.index)]
        r=np.c_[R['T-bills'],R[n]]; f=np.c_[0*R['T-bills'],F[n]]
        if how=='pair': o[w]=np.mean([R[c].values[i]-line(F[c].values[i],f[i],r[i]) for i in range(len(r))])
        else: o[w]=R[c].mean()-line(AG[how](F[[c]].values)[0],AG[how](f),r.mean(0),cub)
    return pd.Series(o)
def say(a,t=''):
    s=a[a.index.str[0]!='o']; o=a[a.index.str[0]=='o']; print(f'{t:44s} stress {s.mean():+.3f} ({s.std(ddof=1)/len(s)**.5:.3f}) med {s.median():+.2f} pos {(s>0).sum()}/{len(s)} | ordinary {o.mean():+.3f} [{o.iloc[0]:+.2f} {o.iloc[1]:+.2f}]')
if __name__=='__main__':
    for b in('X1','X0'):
        for l,m,h in(('median fall (the ruler)','fall','median'),('mean fall','fall','mean'),('90th percentile fall','fall','p90'),('inside-day fall, median','infall','median'),('inside-day fall, 90th','infall','p90'),('equal swing, world means','sw','mean'),('paired in each history, fall','fall','pair'),('paired in each history, inside-day','infall','pair'),('paired in each history, swing','sw','pair')): say(adv('E1',b,m,h),f'E1 v {b}: {l}')
    a=adv('E1'); s=a[a.index.str[0]!='o']; print(a.sort_values().round(2).to_dict()); print('t',s.mean()/(s.std(ddof=1)/26**.5),'wilcoxon',stats.wilcoxon(s).pvalue,'without best 3',s.sort_values()[:-3].mean())
    mm=[adv('E1',sel=lambda i,q=q:i%3==q) for q in range(3)]; [say(x,f'mechanism {"SNT"[q]}') for q,x in enumerate(mm)]; print('swing by mechanism'); [say(adv('E1',m='sw',how='mean',sel=lambda i,q=q:i%3==q),f'mechanism {"SNT"[q]}') for q in range(3)]
    print('PLACEBO: X1 at a stored size against its own other sizes (true answer 0)')
    al=[f'X1k{int(100*q)}' for q in K]+['X1']
    for c in al[:-1]: say(adv(c,riv=[x for x in al if x!=c]),c)
    print('E1 itself: small sizes against X1 line (.true = proportional share of full gain)'); [say(adv(f'E1k{k}'),f'E1k{k}') for k in(5,10,20,30,40,55,70,85)]
    print('E1 at a size against the line of the OTHER E1 sizes (true answer 0)')
    ee=[f'E1k{k}' for k in(5,10,20,30,40,55,70,85)]+['E1']; coarse=['E1k40','E1k55','E1k70','E1k85','E1']
    for c in('E1k5','E1k10','E1k20','E1k30'): say(adv(c,riv=coarse),c+' v coarse E1 grid')
    for c in('E1k55','E1k70','E1k85'): say(adv(c,riv=[x for x in ee if x!=c]),c)
    # bootstrap worlds and histories
    g=np.random.default_rng(3); n=['T-bills']+al+['E1']; st=W[:26]; R=np.stack([piv['ret'].loc[w][n].values for w in st]); F=np.stack([piv['fall'].loc[w][n].fillna(0).values for w in st]); o=[]
    for _ in range(2000):
        v=[]
        for w in g.integers(0,26,26): i=g.integers(0,150,150); r=R[w][i].mean(0); f=np.median(F[w][i],0); v.append(r[-1]-line(f[-1],f[:-1],r[:-1]))
        o.append(np.mean(v))
    print('worlds and histories redrawn: 2.5,50,97.5%',np.quantile(o,[.025,.5,.975]).round(2),'se',np.std(o).round(3))
    q=piv['ret'].join(piv['fall'],lsuffix='_r',rsuffix='_f'); print('E1 less X1 by history: return mean',(q.E1_r-q.X1_r).mean().round(2),'fall lower in',((q.E1_f<q.X1_f).mean()).round(2),'swing ratio',(piv['sw'].E1/piv['sw'].X1).mean().round(3)); c=D[D.name.isin(['X1','E1'])].groupby('name')[['cost','use','exch','under','lossy','wyear']].mean().round(3); print(c)
