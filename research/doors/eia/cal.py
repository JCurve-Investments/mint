import xlrd,numpy as np,pandas as pd,sys
rng=np.random.default_rng(7); N={'CL':'RCLC%d','NG':'RNGC%d','HO':'EER_EPD2F_PE%d_Y35NY_DPG','RB':'EER_EPMRR_PE%d_Y35NY_DPG','PN':'EER_EPLLPA_PE%d_Y44MB_DPG'}
def rd(f):
    import glob
    s=xlrd.open_workbook(glob.glob('/tmp/eia/'+f+'d.xls')[0],logfile=open('/dev/null','w')).sheet_by_index(1); return pd.Series({xlrd.xldate_as_datetime(s.cell_value(i,0),0):s.cell_value(i,1) for i in range(3,s.nrows) if isinstance(s.cell_value(i,1),float)},dtype=float)
def last(p,D):  # last trading days
    o=set(); M=pd.period_range(D[0],D[-1],freq='M')
    for m in M:
        d=D[(D>=m.start_time)&(D<=m.end_time)]
        if len(d)<10: continue
        if p=='CL': x=d[d<m.start_time+pd.Timedelta(days=24)]; b25=m.start_time+pd.Timedelta(days=24); k=3 if b25 in d else 4; o|={x[-k]} if len(x)>=k else set()
        elif p=='NG': o|={d[-3]}
        else: o|={d[-1]}
    return o
E=[];AL=[]
for p,f in N.items():
    C=pd.concat([rd(f%k) for k in(1,2,3,4)],axis=1).dropna(how='all').sort_index(); assert C.index.max()<pd.Timestamp('2025-07-01'); C=C.where(C>0); D=C.index; L=np.log(C.values); ex=last(p,D); n=len(D); e=np.array([d in ex for d in D]); pos=np.flatnonzero(e)
    a=np.nanmean([np.abs(L[j+1,k]-L[j,k+1])<np.abs(L[j+1,k]-L[j,k]) for j in pos if j+1<n for k in(0,1,2) if np.isfinite(L[j+1,k]+L[j,k+1]+L[j,k])]); 
    nx=np.searchsorted(pos,np.arange(n)); dl=np.array([pos[x]-j if x<len(pos) else 99 for j,x in enumerate(nx)]); q=np.where(dl<5,1,0)   # held at close of j for j+1
    near=np.full(n,np.nan); far=near.copy()
    for j in range(n-1):
        sh=1 if e[j] else 0
        for arr,k in((near,q[j]),(far,q[j]+2)): arr[j+1]=L[j+1,k-sh]-L[j,k]
    near[np.abs(near)>.25]=np.nan; far[np.abs(far)>.25]=np.nan; gap=near-far; print(p,D[0].date(),D[-1].date(),n,'calendar right on change days %.2f'%a,'median size of near-far move on change days/other %.4f %.4f'%(np.nanmedian(np.abs(gap[1:][e[:-1]])),np.nanmedian(np.abs(gap[1:][~e[:-1]]))))
    r=pd.Series(near); X=r.fillna(0).cumsum(); hi=X.rolling(20).max().shift(); lo=X.rolling(20).min().shift(); s=((X>hi)*1-(X<lo)*1).values; S=pd.Series(gap).rolling(20,min_periods=18).sum().values; sw=r.rolling(20,min_periods=15).std().values; mv=(X-X.shift(20)).values; ok=r.notna().values
    def rk(z,j): w=z[j-100:j]; w=w[np.isfinite(w)]; return (w<z[j]).mean() if len(w)>=60 and np.isfinite(z[j]) else np.nan
    for j in range(250,n-7):
        if not ok[j] or not sw[j]>0 or not np.isfinite(r.values[j+2:j+7]).all(): continue
        y=r.values[j+2:j+7].sum(); u=rk(S,j); AL.append((p,D[j],u,np.clip(y/sw[j]/5**.5,-4,4)))
        if s[j]==0 or (s[j-5:j]==s[j]).any(): continue
        o=rk(near,j); g=s[j]; E.append(dict(p=p,d=D[j],s=g,raw=g*y,sw=sw[j],y=np.clip(g*y/sw[j]/5**.5,-4,4),S=u if g>0 else 1-u,own=o if g>0 else 1-o,mv=g*mv[j]/sw[j]/20**.5))
