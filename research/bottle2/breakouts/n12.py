"""N1 hurried funds, N2 January reweighting. usage: n12.py dev|exam"""
import sys,numpy as np,pandas as pd; MODE=sys.argv[1]; rng=np.random.default_rng(0)
C=pd.read_parquet('/tmp/bk/cot.parquet'); C['d']=pd.to_datetime(C.d)
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[(y.date<'2025-07-01')&y.m.str.endswith('=F')]
P=y.pivot_table(index='date',columns='m',values='c'); P.columns=[c[:-2] for c in P]; P=P[[c for c in C.m.unique() if c in P]].where(lambda x:x>0); r=np.log(P).diff().clip(-.2,.2); idx=P.index; sd=r.rolling(60,min_periods=40).std()
rk=lambda x:x.rank(axis=1,pct=True)
def boot(x,B=2000):
    g=x.groupby(x.index.to_period('M')).agg(['sum','count']).values; i=rng.integers(0,len(g),(B,len(g))); s=g[i].sum(1); return x.mean(),(s[:,0]/s[:,1]).std()
def clue(a,b): # one-week change of net position over open contracts, against own past year
    n=C.assign(n=(C[a]-C[b])/C.oi).pivot_table(index='d',columns='m',values='n')[P.columns]; x=n.diff(); return (x-x.rolling(52,min_periods=26).mean())/x.rolling(52,min_periods=26).std()
W=clue('ml','ms'); H=clue('pl','ps')
def test(Z,lag=0,hold=5,resid=True,name=''):
    R=[];K=[];M=[];lab=[]
    for t in Z.index:
        # report as of Tuesday, out Friday evening; trade Monday's close
        i=idx.searchsorted(t+pd.Timedelta(days=6))+lag; j=i+hold; u=idx.searchsorted(t,'right')-1
        if j>=len(idx) or u<10: continue
        z=Z.loc[t]; past=(np.log(P.iloc[i]/P.iloc[u-5])/sd.iloc[i]); f=np.log(P.iloc[j]/P.iloc[i])/sd.iloc[i]/hold**.5
        o=z.notna()&past.notna()&f.notna()
        if o.sum()<10: continue
        z,past,f=z[o].clip(-4,4),past[o].clip(-6,6),f[o].clip(-4,4); zz=z.rank()-z.rank().mean()
        if resid: q=past.rank()-past.rank().mean(); zz=zz-q*(zz@q)/(q@q)
        ff=f.rank()-f.rank().mean(); R.append(-(zz@ff)/np.sqrt((zz@zz)*(ff@ff))); w=-zz/zz.abs().sum(); M.append(float((w*f*.1*hold**.5/252**.5).sum()*1)); K.append(idx[i]); lab.append((-zz.get('GC',np.nan)/zz.std(),f.get('GC',np.nan)))
    R=pd.Series(R,K); M=pd.Series(M,K); L=pd.DataFrame(lab,K)
    for n,a,b in (('dev','2006','2015-12-31'),('exam','2016','2025-06-30')):
        if n=='exam' and MODE=='dev': continue
        x=R[a:b]; m=M[a:b]; g=L[a:b].dropna(); print(f'{name:34s} {n:5s} n={len(x)} link %+.3f (%.3f)'%boot(x),'| money pct a year before cost %+.2f (%.2f)'%tuple(100*52*v for v in boot(m)),'| gold alone %+.3f'%g.corr(method='spearman').iloc[0,1])
if __name__=='__main__':
    print('N1: + means prices give back the hurried buying'); test(W,name='MAIN managed money'); test(W,lag=1,name='one more day late'); test(W,hold=10,name='hold 10'); test(W,resid=False,name='without removing price'); test(-H,name='producers, sign turned'); S=W.shift(26); test(S,name='placebo 26 weeks'); test(W,lag=-3,name='(not tradable: before publication)')
    if MODE=='exam':
        print('N2 January'); out=[]
        for yr in range(2003,2026):
            for mo in range(1,13):
                D=idx[(idx.year==yr)&(idx.month==mo)]
                D0=idx[idx<pd.Timestamp(yr,mo,1)]
                if len(D)<18 or not len(D0): continue
                i4=idx.get_loc(D[3]); i5=i4+1; i10=i4+6; base=idx.searchsorted(pd.Timestamp(yr-1,mo,8)); 
                if base>=i4 or i10+10>=len(idx): continue
                g=r.iloc[base+1:i4+1].sum(min_count=150); f=r.iloc[i5+1:i10+1].sum(min_count=4); a=r.iloc[i10+1:i10+11].sum(min_count=8); o=g.notna()&f.notna()&a.notna()
                if o.sum()<14: continue
                w=np.sign(g[o].median()-g[o]); w=w/w.abs().sum(); out.append((yr,mo,(w*f[o]).sum()*100,(w*a[o]).sum()*100,o.sum(),100*r.iloc[i5+1:i10+1].sum()['GC']*(np.sign(w.get('GC',0)))))
        O=pd.DataFrame(out,columns='y m win after n gc'.split()); J=O[O.m==1]; Q=O[O.m!=1]; e=lambda x:(x.mean().round(2),(x.std()/len(x)**.5).round(2))
        print('January gain % on 1 of gross',e(J.win),len(J),'after (should turn)',e(J.after),'other months',e(Q.win),'first/second half',e(J.win[:len(J)//2]),e(J.win[len(J)//2:]),'gold alone',e(J.gc),'cost .2'); 
