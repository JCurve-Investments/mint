"""Daily table by size from the reduced files. Uses no price. usage: python3 tab.py SYMBOL"""
import sys,glob,os; import numpy as np,pandas as pd
NB=200; E0=pd.Timestamp('2025-06-30'); ZF=(pd.Timestamp('2022-07-08'),pd.Timestamp('2023-03-21'))   # zero-fee days, both ends included
DT=np.dtype([('h','i8'),('q','f4',(2,NB)),('n','u4',(2,NB))])
def hours(S):
    a=np.concatenate([np.fromfile(f,DT) for f in sorted(glob.glob(f'/tmp/tape/red/{S}-*.bin')) if os.path.exists(f[:-3]+'ok')]); a=a[np.argsort(a['h'],kind='stable')]; assert (np.diff(a['h'])>0).all() and a['h'][-1]*3600<E0.timestamp()+86400; return a
def quant(c,p): # smallest bin whose cumulated share of orders passes p
    s=np.cumsum(c); return int(np.searchsorted(s,p*s[-1],side='right'))
def classes(a,drop=True,big=.95,small=.75):
    """hourly net and gross by class; limits from the past 30 days only (15 present at least). drop = zero-fee days left out of everything"""
    d=a['h']//24; D0=d[0]; nd=d[-1]-D0+1; C=np.zeros((nd,NB)); np.add.at(C,d-D0,a['n'].sum(1)); day=pd.to_datetime(np.arange(D0,D0+nd),unit='D'); have=C.sum(1)>0
    zf=(day>=ZF[0])&(day<=ZF[1]); have&=~(zf&drop); C[~have]=0; lo=np.full(nd,NB); hi=np.full(nd,-1)
    for i in range(nd):
        j=slice(max(0,i-30),i)
        if have[i] and have[j].sum()>=15: c=C[j].sum(0); hi[i]=max(quant(c,big),1); lo[i]=min(quant(c,small),hi[i])
    b=np.arange(NB); L=b[None]>=np.where(hi<0,NB+1,hi)[:,None]; Sm=(b[None]<lo[:,None])&(hi>=0)[:,None]; i=d-D0; o={}
    for nm,M in(('L',L),('S',Sm),('M',(hi>=0)[:,None]&~L&~Sm),('A',np.repeat((hi>=0)[:,None],NB,1))):
        m=M[i]
        for k,z in(('v','q'),('n','n')): x=a[z].astype(float); buy=(x[:,1]*m).sum(1); sel=(x[:,0]*m).sum(1); o[f'{nm}{k}_net']=buy-sel; o[f'{nm}{k}_all']=buy+sel
    H=pd.DataFrame(o,index=pd.to_datetime(a['h']*3600,unit='s')); q=pd.DataFrame(dict(big=10**(hi/20-6),small=10**(lo/20-6),ok=hi>=0),index=day); H=H[q.ok.reindex(H.index.floor('D')).values]; return H,q
def daily(H,q): return H.groupby(H.index.floor('D')).sum().reindex(pd.date_range(q.index[0],E0))
def zz(s): s=s.dropna(); return (s-s.rolling(365,min_periods=300).mean())/s.rolling(365,min_periods=300).std()      # past 365 days WITH a value
def I(D,n,k='v',w=7): m=max(1,w-2); return D[f'{n}{k}_net'].rolling(w,min_periods=m).sum()/D[f'{n}{k}_all'].rolling(w,min_periods=m).sum()
def clue(D,k='v',w=7): i=D.index; return (zz(I(D,'L',k,w)).reindex(i)-zz(I(D,'S',k,w)).reindex(i)).clip(-3,3)
def agree(H,q,S):
    P=[daily(H[H.index.hour%2==z],q) for z in(0,1)]
    for nm,f in(('clue',clue),('large',lambda d:I(d,'L')),('small',lambda d:I(d,'S')),('clue by count',lambda d:clue(d,'n'))):
        r=pd.concat([f(p) for p in P],axis=1).dropna().corr('spearman').iloc[0,1]; print(nm,'agreement of odd and even hours %.2f'%r,'full clue about %.2f'%(2*r/(1+r)))
if __name__=='__main__':
    S=sys.argv[1]; a=hours(S); 
    for drop in(True,False):
        H,q=classes(a,drop); D=daily(H,q); print('zero-fee days out' if drop else 'all days','days with classes',D.Av_all.notna().sum(),'days with clue',clue(D).notna().sum(),clue(D).first_valid_index()); g=D.groupby(D.index.year)
        print(pd.DataFrame(dict(big=q.big[q.ok].groupby(q.index[q.ok].year).median(),small=q.small[q.ok].groupby(q.index[q.ok].year).median(),orders_k=g.An_all.median()/1e3,large_n=g.Ln_all.median(),L_share=g.Lv_all.sum()/g.Av_all.sum(),S_share=g.Sv_all.sum()/g.Av_all.sum(),L_net=g.Lv_net.sum()/g.Lv_all.sum(),S_net=g.Sv_net.sum()/g.Sv_all.sum())).round(4).to_string())
        agree(H,q,S)
    H,q=classes(a,True); D=daily(H,q); c=clue(D); w=pd.concat([I(D,n).rename(n) for n in 'LMS'],axis=1); print('links of weekly imbalances',w.corr('spearman').round(2).to_dict())
    t=pd.read_csv('/home/user/mint/research/solve/who2/tape_daily.csv',index_col=0).iloc[:,0]; t.index=pd.to_datetime(t.index); print('with Coinbase clue',round(pd.concat([c.shift(1),t],axis=1).dropna().corr('spearman').iloc[0,1],2)) # its file holds the clue one day later
