"""Real history: every 12-month start since 1 October 2015 (rules run once without a break) and named episodes. Writes out/real_windows.csv."""
from lab import *
calendar(RD); M=NS(**vars(REAL)); M.res=RES; O=candidates(M); nd=RN; F=M.ir; i0=RD.get_loc(T('2015-10-01')); full={c:O[c].r for c in ORDER}; H=None; rows=[]
sw=lambda y:(y-F)[i0:].std(); S={c:sw(full[c])/sw(full['2']) for c in ORDER}; b=M.p[24::24]/M.p[:-1:24]-1
def line(nm,A_,L,kind):
    X=lambda y:y[A_[:,None]+np.arange(L)]; f=X(F); m=X(full['2']); h=np.array([hold(M,a)[:L] for a in A_]) if len(A_)<50 else np.array([hold(M,a)[:L] for a in A_[::1]])
    tot=(lambda y:100*(np.prod(1+y,1)-1)); nb=max((RN-i0)//L,1) if kind=='windows' else 0
    for c in ORDER:
        y=X(full[c]); s=(y-f).std()/(m-f).std() if len(A_)>1 else S[c]; z=scaled(m,f,s); r=tot(y); q=fall(y); d=r-tot(z); sh=(y-f).std()/(h-f).std(); rh=tot(scaled(h,f,sh)); B=100*(np.prod(1+X(b),1)-1)
        rows.append(dict(window=nm,candidate=c,starts=len(A_),bitcoin=np.median(B),return_median=np.median(r),return_1in10=np.quantile(r,.1),return_worst=r.min(),fall_median=np.median(q),fall_1in10=np.quantile(q,.9),fall_worst=q.max(),chance_loss=100*(r<0).mean(),share=s,less_rival=d.mean(),less_rival_err=d.std()/max(nb,1)**.5 if nb else np.nan,less_hold=(r-rh).mean(),fall_rival=np.median(fall(z)),lowest_cash=100*min(O[c].cash[a:a+L].min() for a in A_[::max(len(A_)//400,1)])))
al=np.arange(i0,RN-365); line('every 12-month start since October 2015',al,365,'windows'); line('every 12-month start since January 2020',np.arange(a0,RN-365),365,'windows')
for nm,x,y in(('December 2017 to December 2018','2017-12-17','2018-12-15'),('March 2020','2020-03-01','2020-03-31'),('May 2021','2021-05-01','2021-05-31'),('November 2021 to November 2022','2021-11-08','2022-11-21'),('March to September 2024','2024-03-13','2024-09-06')): a=RD.get_loc(T(x)); line(nm,np.array([a]),RD.get_loc(T(y))-a+1,'one')
D=pd.DataFrame(rows); D.to_csv(HERE+'/out/real_windows.csv',index=False,float_format='%.4g'); pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200); print(D.round(1).to_string(index=False)); print({c:round(S[c],2) for c in ORDER})
