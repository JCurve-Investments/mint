"""money form, E1 spells, repairs"""
import sys; src=sys.argv; from i1 import *
sys.path.insert(0,'/home/user/mint/research/bottle2'); import base; from base import *
import itertools
import warnings; warnings.filterwarnings('ignore')
W=real.gld(); w,V=weights(W); e=w['E1']; d=pd.DatetimeIndex(W['days']); u=resid(20)
lo,hi=dict(dev=('2006-01-01','2016-01-01'),exam=('2016-01-01','2025-07-01'),late=('2024-01-01','2025-07-01'))[part]; I=(d>=lo)&(d<hi)
def money(x,lag=1):
    s=np.sign(np.nan_to_num(x.shift(lag).reindex(d).values)); r_=one(W,np.minimum(e*(1+.25*s),1.),V)[0]; return r_
def sc(x): x=x[I[:len(x)]]-W['ir'][:len(x)][I[:len(x)]]/252; return x.mean()/x.std()*252**.5,252*100*x.mean()/x.std()*0.08/252**.5*1
b=money(u*0); m=money(u); S=lambda x: sc(x)[0]
off=[S(money(pd.Series(np.roll(u.values,k),index=u.index))) for k in np.linspace(300,len(u)-300,100).astype(int)]
print(part,'E1 Sharpe %.3f'%S(b),'with flow %.3f'%S(m),'day later %.3f'%S(money(u,2)),'shifted copies mean %.3f sd %.3f, share as good %.2f'%(np.mean(off),np.std(off),np.mean(np.array(off)>=S(m))))
print(' added points a year at 8%% swing: %.2f'%(8*(S(m)-S(b))))
# spells
X=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); hd=X.held>.05; s=(hd!=hd.shift()).cumsum(); f1=f-0; T=[]
for k,q in X[hd].groupby(s[hd]):
    t0=q.index[0]; i=c.index.get_loc(t0); T.append(dict(start=t0,n=len(q),false=bool(q.false.iloc[0]),pay=100*(q.e1-q.tb).sum(),u20=u.iloc[i-1],u60=resid(60).iloc[i-1] if len(T)<0 else np.nan,first20=resid(5).iloc[i+5:i+21:5].mean(),raw20=100*f.iloc[i-20:i].sum(),mom20=100*r.iloc[i-19:i+1].sum()))
T=pd.DataFrame(T)
if part=='dev': T=T[T.start<'2016']; 
print(T.round(2).to_string())
R0=np.random.default_rng(3)
for z in('u20','first20','raw20','mom20'):
    q=T.dropna(subset=[z]); A=lambda fl:np.mean([(a>b)+.5*(a==b) for a in q[z][~fl] for b in q[z][fl]]); a0=A(q.false.values); sh_=[A(R0.permutation(q.false.values)) for _ in range(2000)]; print(' spells',z,f'n={len(q)} false={q.false.sum()} right order {a0:.2f} (chance .50, sd {np.std(sh_):.2f}) p={np.mean(np.abs(np.array(sh_)-.5)>=abs(a0-.5)-1e-9):.2f}')
D=pd.DataFrame(dict(u=u.shift(1),y=X.e1-X.tb,h=hd)).dropna(); D=D[D.h&(D.index>=lo)&(D.index<hi)]; print(' held days: E1 pace with money entering %.1f, leaving %.1f log-ish points a year'%tuple(25200*D.y[k].mean() for k in(D.u>0,D.u<=0)), 'share',round((D.u>0).mean(),2))
# repairs
pr=hold().prem.reindex(c.index); 
print(' why: same-20-day link of raw flow and price',link(f.rolling(20).sum().shift(-22),c,20))
print(' repair R1 fund premium, 5 days -> next 5',link(pr.rolling(5).mean(),c,5),' R1 20->20',link(pr.rolling(20).mean(),c,20))
print(' repair R2 u60 -> next 60',link(resid(60),c,60),'raw120->60',link(f.rolling(120).sum(),c,60))
pp=np.log(c).diff(120); D=sel(pd.DataFrame(dict(u=u,y=fwd(c,20,1),a=c.rolling(50).mean()>c.rolling(200).mean())).dropna()); fn=lambda q:rc(q.u,q.y); print(' R3 only while E1 holds, u20->20',[(k,round(fn(D[D.a==k]),3),round(boot(fn,D[D.a==k],20),3)) for k in(True,False)])
f120=f.rolling(120).sum(); 
def part_(u_,m_,H): # link net of a control
    D=sel(pd.DataFrame(dict(u=u_,m=m_,y=fwd(c,H,1))).dropna()); 
    def fn(q): a,b,m=[rankdata(q[k]) for k in('u','y','m')]; m=m-m.mean(); z=lambda x:x-x.mean()-m*((x-x.mean())@m)/(m@m); return np.corrcoef(z(a),z(b))[0,1]
    b=(D.index.year*2+(D.index.month>6)); un=np.unique(b); ix=[np.flatnonzero(b==k) for k in un]; o=[fn(D.iloc[np.concatenate([ix[j] for j in R.integers(0,len(un),len(un))])]) for _ in range(500)]
    return f'{fn(D):+.3f} ({np.std(o):.3f}, half-year blocks)'
print(' R4 net of 120-day price move',part_(f120,pp,60),' R4 with next to no control',part_(f120,pd.Series(R.normal(size=len(c)),index=c.index),60),'price alone',link(pp,c,60))
sh=[np.corrcoef(rankdata(q.u),rankdata(q.y))[0,1] for q in [sel(pd.DataFrame(dict(u=np.roll(f120.fillna(0).values,k),y=fwd(c,60,1).values),index=c.index).dropna()) for k in range(300,4900,100)]]; print(' R4 shifted copies sd %.3f'%np.std(sh))
hv=[('2016-01-01','2020-10-01'),('2020-10-01','2025-07-01')] if part=='exam' else [('2005-01-01','2010-07-01'),('2010-07-01','2016-01-01')]
for nm,a,H in(('u5',resid(5),5),('u20',u,20),('R1',pr.rolling(5).mean(),5),('R4',f120,60)):
    D=pd.DataFrame(dict(u=a,y=fwd(c,H,1))).dropna(); print('  halves',nm,[round(rc(D.u[x:y],D.y[x:y]),3) for x,y in hv],'day later',link(a,c,H,2))
