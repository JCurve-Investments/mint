from act import *
x=old(); x=x[x.index<'2015-12-31 22:00']; w=world(x); e=events(w); e.to_pickle('/tmp/g7/tk/ev_dev.pkl')
print(len(w['D']),len(e),e.groupby(e.D.dt.year).size().to_dict()); print(e[['A','V','P','qA','qV','qP']].corr().round(2)); print(e[['A','V','t','sw']].describe().round(3))
# planted check: same clues, noise outcome plus .5 x rank A
f=e.copy(); z=[]
for _ in range(200): f['y5']=rng.normal(size=len(f))+.5*f.qA; a=slope(f,['qA','qV'],'y5',60); z.append(a[0]/a[1]>2)
print('planted .5 found',np.mean(z)); table('dev','gold old 2004-15',e)
