"""F6 first notice day x size; F7 Chinese closures"""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from pool import *
R=np.random.default_rng(1)
MON=dict(GC=(2,4,6,8,12),SI=(3,5,7,9,12),HG=(3,5,7,9,12),PL=(1,4,7,10),PA=(3,6,9,12)); F=[]; O_=[]; CN=[]
for m,mo in MON.items():
    c=Y(m+'=F').close; l=np.log(c); ix=c.index; z=on(cotz(m),ix,8); last=pd.Series(ix,ix).groupby([ix.year,ix.month]).max()   # last trading day of the month = first notice day
    ev=[]
    for (y,mm),d in last.items():
        if (mm%12+1) in mo and (d>=pd.Timestamp('2001-01-01')) and d<pd.Timestamp('2025-06-28'):
            i=ix.get_loc(d)
            if i>8: ev.append((d,z.iloc[i-7],l.iloc[i-1]-l.iloc[i-6]))      # window: close 6 sessions before to close the day before; size known a day before entry
    e=pd.DataFrame(ev,columns=['d','u','y']).set_index('d').dropna(); F.append(e); a=pd.DataFrame(dict(u=z.shift(1),y=l.shift(-5)-l)).dropna()['2001':]; w=pd.Series(False,ix); 
    for d in e.index: i=ix.get_loc(d); w.iloc[max(0,i-11):i]=True
    O_.append(a[~w.reindex(a.index)]); print(m,'events',len(e),'mean window return % when crowded long (z>1)',round(100*e.y[e.u>1].mean(),2),'n',(e.u>1).sum(),'otherwise',round(100*e.y[e.u<=1].mean(),2))
def boot(Z,n=1000):
    st=lambda Q:np.nanmean([rc(d.u,d.y) for d in Q if len(d)>10]); b=[d.index.year*4+d.index.quarter for d in Z]; U=np.unique(np.concatenate(b)); o=[]
    for _ in range(n): q=U[R.integers(0,len(U),len(U))]; o.append(st([d.iloc[np.concatenate([np.flatnonzero(x==k) for k in q])] for d,x in zip(Z,b)]))
    return st(Z),np.std(o)
print('F6 link of size with window return: %+.3f (%.3f)'%boot(F),'each',[round(rc(d.u,d.y),3) for d in F]); print('   all other weeks: %+.3f (%.3f)'%boot(O_,200)); H=lambda a,b:boot([d[a:b] for d in F],300); print('   to 2012 %+.3f (%.3f)'%H(None,'2012'),' 2013 on %+.3f (%.3f)'%H('2013',None))
# F7
s=Y('000001.SS').index; gap=pd.Series(s[1:]-s[:-1],s[:-1]).dt.days; E=[(a,a+pd.Timedelta(days=int(k))) for a,k in gap.items() if k>=8 and a.year>=2004 and a.month in(1,2,9,10)]; print('closures',len(E),[str(a.date()) for a,_ in E][:50])
def seven(shift=0):
    V=[]
    for a,b in E:
        r=[]
        for m in('GC','SI','HG'):
            l=np.log(Y_[m]); ix=l.index; sd=l.diff().rolling(120).std()*5**.5; A=a+pd.Timedelta(weeks=shift); B=b+pd.Timedelta(weeks=shift); i=ix.searchsorted(A,'right')-1; j=ix.searchsorted(B)-1      # last session up to the last Chinese day; last session before reopening
            if j+5>=len(ix): continue
            r.append([(l.iloc[i]-l.iloc[i-5])/sd.iloc[i-6],(l.iloc[j+5]-l.iloc[j])/sd.iloc[i-6],(l.iloc[j]-l.iloc[i])/sd.iloc[i-6]])
        V.append(np.array(r))
    return V
Y_={m:Y(m+'=F').close for m in('GC','SI','HG')}; V=seven(); D=np.array([v.mean(0) for v in V]); G=np.array([v[0] for v in V]); x=D[:,1]-D[:,0]; print('F7 after less before, in 5-day swings: %+.3f (%.3f)'%(x.mean(),x.std(ddof=1)/len(x)**.5),'before %+.3f (%.3f) after %+.3f (%.3f) during %+.3f'%(D[:,0].mean(),D[:,0].std()/len(x)**.5,D[:,1].mean(),D[:,1].std()/len(x)**.5,D[:,2].mean()),'gold alone %+.3f (%.3f)'%((G[:,1]-G[:,0]).mean(),(G[:,1]-G[:,0]).std()/len(x)**.5)); h=len(x)//2; print('   halves',x[:h].mean().round(3),x[h:].mean().round(3))
print('   same calendar moved by weeks',{k:round(float(np.mean([v.mean(0)[1]-v.mean(0)[0] for v in seven(k)])),3) for k in(-8,-7,-6,-5,-4,-3,3,4,5,6,7,8)})
