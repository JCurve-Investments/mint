import warnings; warnings.filterwarnings('ignore')
src=open('run.py').read().split('E=[];AL=[]')[0]; exec(src)
for p,f in N.items():
    C=pd.concat([rd(f%k) for k in(1,2,3,4)],axis=1).dropna(how='all').sort_index(); C=C.where(C>0); L=np.log(C.values); D=C.index; ex=last(p,D); pos=np.array([i for i,d in enumerate(D) if d in ex]); out=[]
    for o in range(-4,5):
        j=pos+o; j=j[(j>=0)&(j+1<len(D))]; R=np.stack([L[j+1,k]-L[j,k+1] for k in(0,1,2)],1); out.append(round(float(np.nanmedian(np.nanstd(R,axis=1)))*1e4,1))
    yr=[]
    for a,b in((1980,1995),(1995,2010),(2010,2025)):
        v=[]
        for o in range(-4,5):
            j=pos[(D[pos].year>=a)&(D[pos].year<b)]+o; j=j[(j>=0)&(j+1<len(D))]; R=np.stack([L[j+1,k]-L[j,k+1] for k in(0,1,2)],1) if len(j) else np.full((1,3),np.nan); v.append(np.nanmedian(np.nanstd(R,axis=1)))
        yr.append(int(np.nanargmin(v))-4 if np.isfinite(v).any() else None)
    print(p,'spread of the three returns by shift -4..4 (bp):',out,'best shift by era',yr)
