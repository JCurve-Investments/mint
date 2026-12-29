"""Own recomputation of the exam from the raw pickles. No project code."""
import glob,numpy as np,pandas as pd
from scipy import stats
pd.set_option('display.width',220,'display.max_columns',40)
def load(b,s): return pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f'/tmp/fu/{b}_{s}_*.pkl'))],ignore_index=True)
KS=[.25,.4,.55,.7,.85]
def grid(D,b,m):
    """histories x size, for a measure; T-bills at size 0 = 0 risk"""
    n=[f'{b}k{int(100*k)}' for k in KS]+[b]; P=D[D.name.isin(n)].pivot_table(index=['world','h'],columns='name',values=m)[n]; return P
def adv(D,c,b,risk,mode,avg='mean'):
    """per world: candidate less rival at the same risk. mode world: average risk by world first; pair: inside every history. avg: how returns are averaged"""
    R=grid(D,b,'ret'); F=grid(D,b,risk); t=D[D.name=='T-bills'].set_index(['world','h']).ret; q=D[D.name==c].set_index(['world','h']).reindex(R.index); R.insert(0,'0',t); F.insert(0,'0',0.); out={}
    ag={'median':lambda x:np.median(x,0),'mean':lambda x:np.mean(x,0),'p90':lambda x:np.quantile(x,.9,axis=0)}
    if mode=='pair':
        v=[]
        for a in range(len(q)):
            f,r=F.values[a],R.values[a]; x=q[risk].values[a]; v.append(q.ret.values[a]-ip(x,f,r))
        s=pd.Series(v,q.index).groupby('world'); return s.mean() if avg=='mean' else s.median()
    for w in q.index.levels[0]:
        f=ag[mode](F.loc[w].values); r=(np.mean if avg=='mean' else np.median)(R.loc[w].values,0); x=ag[mode](q.loc[w][[risk]].values)[0]; y=(np.mean if avg=='mean' else np.median)(q.loc[w].ret.values); out[w]=y-ip(x,f,r)
    return pd.Series(out)
def ip(x,f,r):
    i=np.argsort(f); f,r=f[i],r[i]
    if x<=f[-1]: return np.interp(x,f,r)
    return r[-1]+(r[-1]-r[0])/(f[-1]-f[0])*(x-f[-1])            # beyond the rival's full size: along the line from T-bills
def say(a): s=a[[w for w in a.index if w[0]!='o']]; o=a[[w for w in a.index if w[0]=='o']]; return f'{s.mean():+.2f} ({s.std(ddof=1)/len(s)**.5:.2f}) med {s.median():+.2f} pos {int((s>0).sum())}/{len(s)} | ord {o.mean():+.2f}'
if __name__=='__main__':
    D=load('exam','final'); print(D.groupby('name').h.nunique().unique(),D.columns.tolist())
    for bank,st,cs in(('exam','final',['D1','D2','D3','D4','H5']),('dev','c3',['D1','D2','D3','D4','H7'])):
        X=load(bank,st)
        for b in('X1','X0'):
            print('==',bank,'against',b)
            for lab,risk,mode,avg in(('median close fall','fall','median','mean'),('median fall, median ret','fall','median','median'),('mean fall','fall','mean','mean'),('90th pct fall','fall','p90','mean'),('inside-day fall median','infall','median','mean'),('inside-day fall mean','infall','mean','mean'),('swing mean','sw','mean','mean'),('paired fall','fall','pair','mean'),('paired swing','sw','pair','mean')):
                print(f'{lab:26s}','  '.join(f'{c}: {say(adv(X,c,b,risk,mode,avg))}' for c in (cs if bank=='exam' and b=='X1' and mode=='median' and avg=='mean' else ['D2'])))
    a=adv(D,'D2','X1','fall','median'); print(a.sort_values().round(2).to_string())
    s=a[a.index.str[0]!='o']; n=len(s); t=s.mean()/(s.std(ddof=1)/n**.5); print('t',t,'two-sided p',2*stats.t.sf(t,n-1),'wilcoxon',stats.wilcoxon(s).pvalue); print('leave one world out',min((s.sum()-s)/(n-1)),max((s.sum()-s)/(n-1)),'without the best 3',s.sort_values()[:-3].mean())
    # selection: worlds AND histories resampled; the best of five forms
    cs=['D1','D2','D3','D4','H5']; g=np.random.default_rng(1); A=pd.DataFrame({c:adv(D,c,'X1','fall','median') for c in cs}); A=A[A.index.str[0]!='o']; Z=(A-A.mean()).values; se=A.std(ddof=1).values/n**.5; tt=A.mean().values/se; mx=[]
    for _ in range(20000): i=g.integers(0,n,n); y=Z[i]; mx.append((y.mean(0)/(y.std(0,ddof=1)/n**.5)).max())
    mx=np.array(mx); print('t by form',dict(zip(cs,tt.round(2))),'p of D2 as best of 5 (one-sided)',(mx>=tt[1]).mean(),'Bonferroni 16 one-sided',min(1,16*stats.t.sf(tt[1],n-1)),'5:',5*stats.t.sf(tt[1],n-1))
    # by mechanism
    for m in range(3): x=adv(D[D.h%3==m],'D2','X1','fall','median'); print('mechanism','RLB'[m],say(x))
    # resample worlds and histories together
    ws=[w for w in D.world.unique() if w[0]!='o']; out=[]
    nm=['T-bills']+[f'X1k{int(100*k)}' for k in KS]+['X1','D2']; Q={m:D[D.name.isin(nm)].pivot_table(index=['world','h'],columns='name',values=m)[nm] for m in('ret','fall')}; R=np.stack([Q['ret'].loc[w].values for w in ws]); F=np.stack([Q['fall'].loc[w].values for w in ws])
    for _ in range(3000):
        v=[]
        for w in g.integers(0,26,26): i=g.integers(0,90,90); r=R[w][i].mean(0); f=np.median(F[w][i],0); v.append(r[-1]-ip(f[-1],f[:-1],r[:-1]))
        out.append(np.mean(v))
    print('bootstrap of worlds and histories: 5%,50%,95%',np.quantile(out,[.025,.05,.5,.95,.975]).round(2),'share<=0',np.mean(np.array(out)<=0))
