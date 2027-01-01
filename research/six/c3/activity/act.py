"""Events and clues. world(name) -> session grids (rows sessions, columns minutes from 17:00 New York); events(w) -> one row per 20-day break."""
import numpy as np,pandas as pd,glob,warnings
warnings.filterwarnings('ignore'); rng=np.random.default_rng(3)
def old():
    x=pd.read_parquet('/tmp/g7/tk/old.parquet').set_index('ts'); k=x.index<'2011-05-08'
    f=lambda i,z: i.tz_localize(z,ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    x.index=f(x.index[k],'Europe/Berlin').append(f(x.index[~k],'Europe/Athens')); x=x[~x.index.duplicated()].sort_index(); x['sp']=x['av']=x['bv']=np.nan; return x
def duk(s):
    x=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'/tmp/g7/tk/m/{s}_*.parquet'))]); x.index=x.index.tz_localize('UTC'); x=x[~x.index.duplicated()].sort_index(); return x[x.index<'2025-06-30 21:00']
def world(x,C=('c','n','sp','av','bv')):
    l=x.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7); wd=l.dayofweek; k=(wd<5)
    # Friday 17:00 on (none) and Sunday evening fall on Saturday / Monday after the shift; Saturday and Sunday rows dropped
    x=x[k]; l=l[k]; D,i=np.unique(l.normalize().values,return_inverse=True); m=l.hour*60+l.minute; w={'D':pd.DatetimeIndex(D)}
    for c in C: a=np.full((len(D),1440),np.nan); a[i,m]=x[c].values; w[c]=a
    need=np.where(w['D'].year<2009,100,300); ok=(~np.isnan(w['c'])).sum(1)>=need
    for c in C: w[c]=w[c][ok]
    w['D']=w['D'][ok]; w['raw']=w['c'].copy(); f=pd.DataFrame(w['c'].ravel()).ffill().values.reshape(w['c'].shape); w['f']=f; w['close']=f[:,-1]; return w
def rv(f,d,t,p): # root of squared 5-minute moves over t..t+59
    j=np.arange(t-1,t+60,5); return np.sqrt((np.diff(np.log(f[d][...,j]),axis=-1)**2).sum(-1))
def events(w,L=20,wait=62):
    D,c,f,n=w['D'],w['raw'],w['f'],w['n']; hi=np.nanmax(c,1); lo=np.nanmin(c,1); cl=np.log(w['close']); R=np.diff(cl,prepend=np.nan); out=[]; N=len(D)
    for d in range(L+1,N):
        if (D[d]-D[d-L]).days>35: continue
        p=np.arange(d-L,d); H,Lw=hi[p].max(),lo[p].min(); x=c[d,60:1321]; u=np.where((x>H)|(x<Lw))[0]
        if not len(u): continue
        t=u[0]+60; s=1 if c[d,t]>H else -1; W=slice(t,t+60); e=c[d,t+wait:t+wait+6]; g=np.where(~np.isnan(e))[0]
        if not len(g): continue
        E=e[g[0]]; sw=np.std(R[p[1:]],ddof=1); r=dict(D=D[d],t=t,s=s,sw=sw,px=E,b0=c[d,t])
        q=np.nansum(n[:,W][p],1); r['A']=np.log(np.nansum(n[d,W])/np.median(q)) if np.median(q)>0 else np.nan
        v=rv(f,p,t,0); r['V']=np.log(rv(f,np.array([d]),t,0)[0]/np.median(v)) if np.median(v)>0 else np.nan
        B=slice(t-60,t); q=np.nansum(n[:,B][p],1); z=np.nansum(n[d,B]); r['P']=np.log(z/np.median(q)) if np.median(q)>0 and z>0 else np.nan
        sz=lambda a: s*(np.log(np.nanmean(w['bv'][a,W],-1))-np.log(np.nanmean(w['av'][a,W],-1)))
        r['S']=sz(d)-np.nanmedian(sz(p)); r['X']=np.log(np.nanmean(w['sp'][d,W])/np.nanmedian(np.nanmean(w['sp'][p,W],-1))); r['spr']=np.nanmean(w['sp'][d,t+60:t+70])
        for k in(1,5,20): r[f'r{k}']=s*(cl[d+k]-np.log(E)) if d+k<N and (D[d+k]-D[d]).days<=k*1.6+4 else np.nan; r[f'y{k}']=np.clip(r[f'r{k}']/sw/np.sqrt(k),-4,4)
        out.append(r)
    e=pd.DataFrame(out).replace([np.inf,-np.inf],np.nan)
    for a in 'AVPSX':
        z=e[a].values; o=np.full(len(z),np.nan)
        for i in range(len(z)):
            h=z[max(0,i-100):i]; h=h[~np.isnan(h)]
            if len(h)>=30 and z[i]==z[i]: o[i]=(h<z[i]).mean()+(h==z[i]).mean()/2-.5
        e['q'+a]=o
    return e
def slope(e,X,y,nb=2000):
    """OLS with means by market and direction; month bootstrap. First X coefficient."""
    e=e.dropna(subset=X+[y]); g=(e.get('m',pd.Series('x',e.index)).astype(str)+e.s.astype(str)).values
    M=np.column_stack([pd.get_dummies(g).values.astype(float),e[X].values]); Y=e[y].values; mo=e.D.dt.year*12+e.D.dt.month; U,i=np.unique(mo,return_inverse=True); k=M.shape[1]
    XX=np.zeros((len(U),k,k)); XY=np.zeros((len(U),k)); np.add.at(XX,i,M[:,:,None]*M[:,None,:]); np.add.at(XY,i,M*Y[:,None])
    b=np.linalg.lstsq(XX.sum(0),XY.sum(0),rcond=None)[0]; j=rng.integers(0,len(U),(nb,len(U))); B=[np.linalg.lstsq(XX[q].sum(0),XY[q].sum(0),rcond=None)[0] for q in j]
    k0=-len(X); return b[k0],np.std(np.array(B)[:,k0]),len(e)
def mean(e,y,nb=2000):
    e=e.dropna(subset=[y]); g=e.groupby(e.D.dt.to_period('M'))[y].agg(['sum','size']).values; j=rng.integers(0,len(g),(nb,len(g))); z=g[j].sum(1); return e[y].mean(),np.std(z[:,0]/z[:,1]),len(e)
def led(step,form,data,r,note=''):
    n=sum(1 for _ in open('LEDGER.csv')); open('LEDGER.csv','a').write(f'{n},{step},{form},{data},{r[0]:.4f},{r[1]:.4f},{note} n={r[2]}\n'); print(f'{step:8}{form:28}{data:22}{r[0]:+.3f} ({r[1]:.3f}) n={r[2]} {note}')
def table(step,name,e):
    led(step,'MAIN bA net of V, 5d',name,slope(e,['qA','qV'],'y5'))
    for f,X,y in(('A alone 5d',['qA'],'y5'),('V alone 5d',['qV'],'y5'),('V net of A 5d',['qV','qA'],'y5'),('bA 1d',['qA','qV'],'y1'),('bA 20d',['qA','qV'],'y20'),('S3 before 5d',['qP','qV'],'y5')): led(step,f,name,slope(e,X,y),'shown')
    if e.qS.notna().any():
        led(step,'S1 size 5d',name,slope(e,['qS','qV'],'y5')); led(step,'S2 spread 5d',name,slope(e,['qX','qV'],'y5'),'expected minus')
        for k in(1,20): led(step,f'S1 size {k}d',name,slope(e,['qS','qV'],f'y{k}'),'shown'); led(step,f'S2 spread {k}d',name,slope(e,['qX','qV'],f'y{k}'),'shown')
    led(step,'bA ups only 5d',name,slope(e[e.s>0],['qA','qV'],'y5'),'shown')
    for k in(1,5,20): led(step,f'no filter mean y{k}',name,mean(e,f'y{k}'),'shown')
