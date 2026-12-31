import pickle,numpy as np,pandas as pd,datetime as dt
from f1 import NY,U
O,C=pickle.load(open('/tmp/bk/aud_a_btc.pkl','rb'))
spy=pd.read_csv('/tmp/opt6/y_SPY.csv',index_col=0,parse_dates=True).index
days=[d for d in spy if pd.Timestamp('2017-08-17')<=d<pd.Timestamp('2025-07-01')]
def ts(d,m):
    x=dt.datetime(d.year,d.month,d.day,tzinfo=NY)+dt.timedelta(minutes=m)   # wall clock arithmetic
    return int(x.astimezone(U).timestamp())
def px(d,m,src=O):
    t=ts(d,m)
    for k in range(10):
        if t-60*k in src: return src[t-60*k]
    return np.nan
def tab(H=960,enter=1,sig=-5,exit=60,dd=days,src=O):
    p=np.array([px(d,H) for d in dd]);q=np.array([px(d,H+sig) for d in dd]);e=np.array([px(d,H+enter,src) for d in dd]);x=np.array([px(d,H+exit,src) for d in dd])
    m=np.r_[np.nan,np.log(q[1:]/p[:-1])]; y=np.log(x/e); s=pd.DataFrame(dict(m=m,y=y,g=-np.sign(m)*y*1e4),index=pd.DatetimeIndex(dd)).dropna(); s['even']=[d.isocalendar()[1]%2==0 for d in s.index]; return s
def st(g):
    n=len(g); k=(g-g.mean()).groupby(g.index.to_period('M')).sum(); w=(g-g.mean()).groupby(g.index.to_period('W')).sum(); return f'n{n} {g.mean():+.1f} day{g.std()/n**.5:.1f} week{(w**2).sum()**.5/n:.1f} month{(k**2).sum()**.5/n:.1f}'
S='2023-06-27'
if __name__=='__main__':
    r=tab(); f=r[S:]; e=f[f.even]
    print('even',st(e.g)); print('odd',st(f[~f.even].g)); print('all',st(f.g))
    for a,b in (('2017-08','2020'),('2021-01-01','2023-06-26'),('2023-06-27','2024-01-10'),('2024-01-11','2024-12-31'),('2025','2025')): print(a,b,st(r.g[a:b]))
    print('2024 cal',st(r.g['2024'])); print('by quarter',f.g.groupby(f.index.to_period('Q')).mean().round(1).to_dict())
    print('variants, even | all: ')
    for nm,k in dict(enter0=dict(enter=0),enter2=dict(enter=2),enter5=dict(enter=5),enter10=dict(enter=10),exit55=dict(exit=55),exit65=dict(exit=65),exit90=dict(exit=90),exit120=dict(exit=120),sig0=dict(sig=0),sig30=dict(sig=-30),closepx=dict(src=C)).items():
        z=tab(**k)[S:]; print(nm,st(z.g[z.even]),'|',st(z.g))
    edt=np.array([dt.datetime(d.year,d.month,d.day,12,tzinfo=NY).dst()!=dt.timedelta(0) for d in f.index]); print('summer',st(f.g[edt]),'winter',st(f.g[~edt]))
    for q in (tab(H=960+60)[S:],): print('fixed-UTC check: 17-18 clock',st(q.g[q.even]))
    for lab,g in (('even',e.g),('all',f.g)):
        s=np.sort(g.values); print(lab,'drop best 1,2,5,10',[round(s[:-k].mean(),1) for k in(1,2,5,10)],'trim 5% each side',round(s[len(s)//20:-(len(s)//20)].mean(),1),'median',round(np.median(s),1),'won',round((s>0).mean(),3),'top5',s[-5:].round(),'low5',s[:5].round())
    G=np.random.default_rng(5); v=e.y.values*1e4; sg=-np.sign(e.m.values); ob=e.g.mean(); pp=np.array([(sg[G.permutation(len(v))]*v).mean() for _ in range(20000)]); print('shuffle p even one-sided',(pp>=ob).mean(),'two',(abs(pp-pp.mean())>=abs(ob-pp.mean())).mean())
    # 24 clocks, both directions, fund era: max statistic by common sign flips by day
    M=pd.DataFrame({h:tab(H=h*60).g for h in range(24)})[S:]; M.to_pickle('/tmp/bk/aud_clocks.pkl'); ev=np.array([d.isocalendar()[1]%2==0 for d in M.index])
    for lab,Z in(('odd',M[~ev]),('even',M[ev]),('all',M)):
        A=Z.fillna(0).values; n=len(A); t=lambda A:A.mean(0)/(A.std(0)/n**.5); t0=t(A); mx=np.array([np.abs(t(A*G.choice([-1,1],(n,1)))).max() for _ in range(4000)]); print(lab,'t of clock16',t0[16].round(2),'rank fade',int((t0>t0[16]).sum()+1),'max-corrected p (24, both ways)',(mx>=t0[16]).mean(),'top',[(h,t0[h].round(1)) for h in np.argsort(-t0)[:4]])
    # early closes
    half=pd.DatetimeIndex('2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24'.split()); print('early closes removed, even',st(e.g[~e.index.isin(half)]))
    print('since 2024-01-11 even',st(e.g['2024-01-11':]),'odd',st(f[~f.even].g['2024-01-11':]))
