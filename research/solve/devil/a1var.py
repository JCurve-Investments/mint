"""after opening their code: what makes +.48 into my +.28/.39: clipping at 8 swings, dividing by the slow target, holding band, form"""
from a1lib import *; from a1sum import est,WU,WD,NH,yr
rng=np.random.default_rng(5); SH=rng.random(100)
for which,W in(('unread',WU),('doors',WD)):
    V={}
    for s,k,d,nm in load(which=='unread'):
        z=prep(s,k,d)
        if not z: continue
        v=z['r']**2; e=ew(v,20); sw=np.sqrt(e*z['ppy']); med=pd.Series(sw).expanding(60).median().values; hh=half(z['ix']); A=200 if z['ppy']<300 else 365
        for form in 'BG':
            u=trend(z['c'],z['ppy'],form)*(~z['still']); u=np.r_[0.,u[:-1]]; size=np.r_[0.,np.minimum(.7*med/np.maximum(sw,1e-4),1.)[:-1]]
            i=np.flatnonzero((u>0)&(size>0)&(np.arange(len(u))>270)); n=len(i)
            if n<300: continue
            sd1=np.r_[np.nan,np.sqrt(e)[:-1]]; lo=min(260,.35*n); hi=n-30; tot=len(u)-270
            for clip in(0,1):
                for nrm in(0,1):
                    x=z['ex'][i].copy()
                    if clip: x=np.clip(x,-8*sd1[i],8*sd1[i])
                    if nrm: x=x/np.r_[1,med[:-1]][i]
                    b=u[i]*x; f=lambda q:np.bincount(hh[i],q,minlength=NH)/math.sqrt(max((q**2).sum()/tot-(q.sum()/tot)**2,1e-20))
                    y=f(b*size[i]); tw=sum(f(b*np.roll(size[i],int(lo+q*(hi-lo)))) for q in SH[:40])/40
                    o=V.setdefault((clip,nrm),{}).setdefault(nm,dict(kind=GR[k],days=np.bincount(hh[270:],minlength=NH)/z['ppy'])); o['S'+form]=(y-tw)*10/math.sqrt(z['ppy'])
    for (c,n),R in V.items():
        R=list(R.values())
        for f in(['SB'],['SG'],['SB','SG']):
            a=est(R,f,W); b=est(R,f,W,yr>=2019); bb=est(R,f,W,yr<2019); print(which,'clip',c,'per own slow swing',n,f,'all %.2f (%.2f) | before 2019 %.2f (%.2f) | since 2019 %.2f (%.2f)'%(a[:2]+bb[:2]+b[:2]),b[2] if c==n else '',flush=True)
