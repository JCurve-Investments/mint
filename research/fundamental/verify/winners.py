"""R3: what the best trades are worth, against skill-free and typical trend benchmarks; states, years, constant exposure."""
import sys, json; sys.path.insert(0,'/home/user/mint/research/fundamental/verify')
from money import *
AA,ZZ='2020-01-01','2025-06-26'
def spells(w,x,a=AA,z=ZZ):
    """w 6-hour exposure held over the step, x its 6-hour price profit -> profit per trade (sum of returns, on the half)"""
    w,x=w[a:z].values,x[a:z].values; on=w>0; k=np.cumsum(on&~np.r_[False,on[:-1]]); return np.array([x[(k==i)&on].sum() for i in range(1,k.max()+1)]),k,on
def book_steps(p,W): h=W.shift(1).fillna(0); return h,h*p.pct_change().fillna(0)
Ks=(1,3,5,10)
def lost(t): s=np.sort(t)[::-1]; return [s[:k].sum() for k in Ks]
P6=btc6(); B,W,G=mine(); h,x=book_steps(P6,W); t,k,on=spells(h,x); yrs=2004/365; acc=acct(B,G)[AA:ZZ]; R={}
R['trades']=dict(n=len(t),per_year=round(len(t)/yrs,1),win_rate=round(float((t>0).mean()),3),mean_pct=round(100*t.mean(),2),median_pct=round(100*float(np.median(t)),2),total_points_on_half=round(100*t.sum(),1),top5_share=round(np.sort(t)[::-1][:5].sum()/t.sum(),3),top=[round(100*v,1) for v in np.sort(t)[::-1][:10]])
print(R['trades']); K_=pd.Series(k,h[AA:ZZ].index); O1=pd.Series(on,K_.index); xs=x[AA:ZZ]; day=(xs.index-pd.Timedelta('6h')).normalize()
o=np.argsort(t)[::-1]
for n in (0,)+Ks:
    m=O1&K_.isin(o[:n]+1); r=(acc-.5*xs.where(m,0).groupby(day).sum().reindex(acc.index).fillna(0)); R[f'MINT without best {n} trades']=stats(r,AA,ZZ); print(n,R[f'MINT without best {n} trades'])
m=(1+acc).groupby(acc.index.to_period('M')).prod()-1
for n in (1,3,6):
    b=m.nlargest(n).index; r=acc.where(~acc.index.to_period('M').isin(b),tb().shift(1).reindex(acc.index)/365); R[f'MINT without best {n} months']=stats(r,AA,ZZ); print('months',n,R[f'MINT without best {n} months'])
hold_m=.5*rd('bn').c4.pipe(lambda z:z.set_axis(z.index+pd.Timedelta('1h'))).pipe(lambda z:z[z.index.hour==0]).pct_change()
# benchmarks: points of yearly simple profit lost on the Bitcoin half, and share of total
my=[100*v/yrs for v in lost(t)]; tot=100*t.sum()/yrs; g=np.random.default_rng(1)
def summ(L,name):
    L=np.array(L); T=L[:,0]; X=L[:,1:]; q=lambda a:[round(float(v),1) for v in np.percentile(a,[5,50,95])]; d={'total':q(T)}
    for i,kk in enumerate(Ks): d[f'lost best {kk}']=dict(mint=round(my[i],1),bench=q(X[:,i]),pct_of_bench_below=round(float((X[:,i]<my[i]).mean()),2)); d[f'left after best {kk}']=dict(mint=round(tot-my[i],1),bench=q(T-X[:,i]),pct_of_bench_below=round(float((T-X[:,i]<tot-my[i]).mean()),2))
    s=X[:,2]/T; d['share of best 5 (benchmarks with total over 10 pts)']=dict(mint=round(my[2]/tot,2),bench=q(s[T>10]),n=int((T>10).sum())); d['top5 over sd']=0; R[name]=d; print(name); [print('  ',a,b) for a,b in d.items()]
r6=P6.pct_change().fillna(0); hh=h[AA:ZZ]; rr=r6[AA:ZZ].values; L=[]
for _ in range(1000):
    s=int(g.integers(120,len(hh)-120)); hs=pd.Series(np.roll(hh.values,s),hh.index); a,_,_=spells(hs,hs*rr); L.append([100*a.sum()/yrs]+[100*v/yrs for v in lost(a)])
summ(L,'same positions on random dates')
def resim(block,n):
    L=[]; Q=r6['2019-10-01':ZZ].iloc[3:]; Q=Q[Q.index>='2019-10-01 06:00']; D=Q.values[:len(Q)//4*4].reshape(-1,4); N=2004+92; idx=pd.date_range('2019-10-01',periods=N*4,freq='6h')
    for _ in range(n):
        st=g.integers(0,len(D)-block+1,N//block+1); d=np.concatenate([D[a:a+block] for a in st])[:N]; p=pd.Series(100*np.cumprod(1+np.r_[0,d.ravel()[:-1]]),idx); _,w=btc(px=p,start='2019-10-01',**K); hh_,xx=book_steps(p,w); a,_,_=spells(hh_,xx,'2020-01-01','2030'); L.append([100*a.sum()/yrs]+[100*v/yrs for v in lost(a)])
    return L
summ(resim(1,300),'rule on reshuffled days (same average rise, no trends)'); summ(resim(60,300),'rule on 60-day pieces of history (typical trend rule)')
# years and states
T3=tb().shift(1); pb=P6[P6.index.hour==0].pct_change().shift(-1); pb=pb[AA:ZZ]; pg=rd('y_GCF').close.dropna().pct_change().reindex(pb.index).fillna(0)
wb,wg=B.w[AA:ZZ].mean(),G.w[AA:ZZ].mean(); car=.75*.03/365-.01/365
bh=.5*pb+.5*pg; ce=.5*(wb*pb-wb*.03/365+car)+.5*(wg*pg+(1-wg)*(T3.reindex(pb.index)-.0025)/365); R['average exposure']=dict(btc=round(float(wb),3),gold=round(float(wg),3))
R['buy and hold 50/50, daily reset']=stats(bh,AA,ZZ); R['constant exposure of the same average size']=stats(ce,AA,ZZ); print(R['average exposure'],R['buy and hold 50/50, daily reset'],R['constant exposure of the same average size'])
c=1.0; diff=(acc-ce); 
def boot(d,L=91,n=4000):
    d=d.values; N=len(d); s=np.random.default_rng(3).integers(0,N-L+1,(n,N//L)); C=np.r_[0,np.cumsum(d)]; return 36500*((C[s+L]-C[s]).sum(1)/(N//L*L)).std()
R['timing gain over constant exposure']=dict(points=round(36500*float(diff.mean()),2),se=round(float(boot(diff)),2),btc_part=round(36500*float((.5*(B.price+B.cost)[AA:ZZ]-.5*wb*pb).mean()),2),gold_part=round(36500*float((.5*(G.price+G.cost)[AA:ZZ]-.5*wg*pg).mean()),2)); print(R['timing gain over constant exposure'])
al=acct(B,G)['2016':'2025-06-30']; Y={}
for y,z in al.groupby(al.index.year): 
    i=z.index; Y[int(y)]=dict(mint=round(100*float((1+z).prod()-1),1),btc=round(100*float((1+P6[P6.index.hour==0].pct_change().shift(-1).reindex(i).fillna(0)).prod()-1),1),gold=round(100*float((1+rd('y_GCF').close.dropna().pct_change().reindex(i).fillna(0)).prod()-1),1),fall=round(100*float(((1+z).cumprod()/np.maximum((1+z).cumprod().cummax(),1)-1).min()),1))
R['years']=Y; [print(a,b) for a,b in Y.items()]
qb=P6[P6.index.hour==0].pct_change().shift(-1).reindex(al.index).fillna(0); Q=al.index.to_period('Q'); qr=qb.groupby(Q).transform(lambda z:(1+z).prod()-1); T_={}
for n,m in {'Bitcoin quarter up over 20%':qr>.2,'Bitcoin quarter -10% to +20%':(qr<=.2)&(qr>=-.1),'Bitcoin quarter below -10%':qr<-.1}.items(): T_[n]=dict(days=int(m.sum()),mint_pts_a_year=round(36500*float(al[m].mean()),1),btc=round(36500*float(qb[m].mean()),1)); print(n,T_[n])
R['states']=T_; json.dump(R,open('/home/user/mint/research/fundamental/verify/r3_winners.json','w'),indent=1,default=float)
