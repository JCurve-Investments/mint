"""S4 short both leveraged funds. usage dev|exam"""
import sys,warnings; warnings.filterwarnings('ignore'); from com import *
Y=lambda s:pd.read_csv(f'/tmp/bk/structure/yh/{s}.csv',index_col=0,parse_dates=True)
DEV=[('UGL','GLL','GLD',2),('DGP','DZZ','GLD',2),('AGQ','ZSL','SLV',2),('NUGT','DUST','GDX',3),('JNUG','JDST','GDXJ',3),('GDXU','GDXD','GDX',3)]
EX=[('UCO','SCO','USO',2),('OILU','OILD','XOP',3),('GUSH','DRIP','XOP',3),('ERX','ERY','XLE',3),('DIG','DUG','XLE',2),('BOIL','KOLD','UNG',2)]
def ret(p):
    a,b,u,_=p; d=pd.concat([Y(a).a,Y(b).a,Y(u).a],axis=1).dropna(); d.columns=['a','b','u']; return d.pct_change().dropna()
def short(r,when='W',bor=.06,cost=.001):
    """equity 1, .5 short in each; returns excess over T-bills by day"""
    ix=r.index; A,B=r.a.values,r.b.values; key={'D':np.arange(len(ix)),'W':ix.to_period('W-FRI').astype('int64') if hasattr(ix.to_period('W-FRI'),'astype') else 0,'M':ix.to_period('M').astype('int64'),'band':None}[when]; o=np.zeros(len(ix)); xa=xb=0.; new=True; gap=np.r_[1,np.diff(ix.values).astype('timedelta64[D]').astype(int)]
    for i in range(len(ix)):
        c=0.
        if new: c=cost*(abs(.5-xa)+abs(.5-xb)); xa=xb=.5
        g=-xa*A[i]-xb*B[i]-bor*(xa+xb)*gap[i]/365-c; o[i]=g; e=1+g; xa*=(1+A[i])/e; xb*=(1+B[i])/e
        new=(abs(xa-xb)>.1) if when=='band' else (i+1<len(ix) and key[i+1]!=key[i])
        if e<=.05: o[i]=-1; break
    return pd.Series(o,ix)
def spl(d): return d.replace([np.inf,-np.inf],np.nan)
if __name__=='__main__':
    mode=sys.argv[1]; S={}
    for p in DEV+EX:
        if mode=='dev' and p in EX: continue
        r=ret(p); r=r[r.index<END]
        bad=r[(r.a+r.b).abs()>.12]; print(p,r.index[0].date(),len(r),'days where the two funds do not mirror (>12%):',len(bad),[(str(i.date()),round(x.a,2),round(x.b,2),round(x.u,3)) for i,x in bad.head(4).iterrows()])
        S[p[:2]]={k:short(r,**a) for k,a in {'weekly 6%':{},'3%':dict(bor=.03),'10%':dict(bor=.10),'daily':dict(when='D'),'monthly':dict(when='M'),'band':dict(when='band'),'no costs':dict(bor=0,cost=0),'double cost':dict(cost=.002)}.items()}; S[p[:2]]['r']=r
    def cells():
        d=[p[:2] for p in DEV]; e=[p[:2] for p in EX]
        if mode=='dev': return {'dev metals <2024':(d,slice(None,'2023-12-31'))}
        return {'EXAM oil gas all':(e,slice(None,None)),'metals 2024+':(d,slice('2024',None))}
    for n,(L,w) in cells().items():
        for k in list(S[L[0]])[:-1]:
            b=pd.DataFrame({'/'.join(q):S[q][k][w] for q in L}); m=b.mean(axis=1).dropna(); print(f'{n:18s} {k:12s}',desc(m,252),{c:f(blk(b[c],'M',252)) for c in b} if k in('weekly 6%','no costs') else '')
        m=pd.DataFrame({q:S[q]['weekly 6%'][w] for q in L}).mean(axis=1).dropna(); print('   gold weak:',cond(m,LG,252),'\n   btc weak:',cond(m,LB,252)); wk=m.resample('W-FRI').sum(); print('   worst weeks',wk.nsmallest(5).mul(100).round(1).to_dict()); print('   by year',m.groupby(m.index.year).sum().mul(100).round(1).to_dict())
        # what is it: weekly gross gain on (sum of squares - square of the sum) of the asset
        for q in L:
            p=[x for x in DEV+EX if x[:2]==q][0]; r=S[q]['r'][w]; g=S[q]['no costs'][w]; u=np.log1p(r.u); W=u.index.to_period('W-FRI'); X=(u**2).groupby(W).sum()-u.groupby(W).sum()**2; z=pd.concat([g.groupby(W).sum(),X],axis=1).dropna(); c=np.polyfit(z.iloc[:,1],z.iloc[:,0],1); R2=np.corrcoef(z.iloc[:,0],z.iloc[:,1])[0,1]**2; print('  ',q,f'weekly gain = {c[1]*5200:+.1f} a year + {c[0]:.1f} x (daily squares - square of the week), fit {R2:.2f}; path part {5200*c[0]*z.iloc[:,1].mean():+.1f} a year')
    # placebo-free arithmetic: one-day shock right after levelling
    for a,L in(('gas x2 in a day, 2x pair',2),('silver -30%, 2x pair',2)): m=1. if 'gas' in a else -.3; print(a,'bull',round(L*m,2),'bear',round(max(-L*m,-1),2),'account',round(-.5*L*m-.5*max(-L*m,-1),2))
    r=S[('UGL','GLL')]['r'][:'2023']; r2=r.copy(); r2.a-=.06/252; r2.b-=.06/252; print('plant 6 a year: ',f(blk(short(r2)-short(r),'M',252)))
