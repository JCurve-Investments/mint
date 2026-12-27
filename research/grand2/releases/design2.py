"""Full design with amendment 1: grids, max-statistic shuffles, H5-H7; freezes the choices. Only events before 2023."""
from design import *; import nowcast
e=events.build(); M=events.moments(e); O=json.load(open('out/design.json')); FZ={}
FAMS=('CPI','NFP','CPI+NFP','claims','all')
def grid(c,M,quick=False):
    A=arr(c); res=[]
    for f in FAMS:
        _,m=rows(c,f,M); m=m[m.t<SPLIT].reset_index(drop=True); 
        for d in (1,5):
            for h in (30,240,1440):
                r=ret(A,m.i,d,d+h); co=fee(c)+slip(A,m.i,d,c)
                for th in (0,.5):
                    for ru in 'ABC':
                        p=sgn(m,ru).values*(m.s.abs()>th).values; k=(p!=0)&np.isfinite(r)
                        if k.sum()<25: continue
                        x=(p*r)[k]; y=x-co[k]
                        if quick: res.append((y.mean()/y.std(ddof=1)*len(y)**.5,x.mean()/x.std(ddof=1)*len(x)**.5)); continue
                        g=cl(x,m.t[k]); n=cl(y,m.t[k]); res.append((f,d,h,th,ru,int(k.sum()),g[0],n[0],n[1],n[0]/n[1],g[0]/g[1],y.mean()/y.std(ddof=1)*len(y)**.5))
    return res
for c in ('BTC','PAXG'):
    R=pd.DataFrame(grid(c,M),columns='fam d h th rule n gross net se t tg ts'.split()).sort_values('t',ascending=False)
    print(c,len(R),'net>0',(R.net>0).mean().round(2)); print(R.head(10).round(2).to_string()); b=R.iloc[0]
    print(R.sort_values('tg',ascending=False).head(5).round(2).to_string())
    B=[]
    for z in range(120):
        mm=M.copy()
        for ff,g in mm.groupby('fam'): mm.loc[g.index,'s']=rng.permutation(g.s.values)
        q=np.array(grid(c,mm,True)); B.append(q.max(0))
    B=np.array(B); print('max p net',(B[:,0]>=R.ts.max()).mean(),'gross',(B[:,1]>=R.tg.max()).mean())
    O[c+'_grid2']=dict(top=R.head(8).round(2).values.tolist(),n=len(R),max_p_net=float((B[:,0]>=R.ts.max()).mean()),max_p_gross=float((B[:,1]>=R.tg.max()).mean())); FZ['H1' if c=='BTC' else 'H2']={k:(b[k].item() if hasattr(b[k],'item') else b[k]) for k in ('fam','d','h','th','rule')}
    for f in ('CPI','NFP','claims','other'):
        A,m=rows(c,f); m=m[m.t<SPLIT]
        for lab,q in (('to2019',m[m.t<'2020']),('2020-22',m[m.t>='2020']),('cpi>3',m[m.hot]),('cpi<=3',m[~m.hot])):
            if len(q)>8:
                v={str(h):[round(float(x),2) for x in slope(q.s,ret(A,q.i,-1,h),q.t)] for h in (0,1,2,5,15,30,60,240,1440)}; O[f'{c}_speed_{f}_{lab}']=v
                d=slope(q.s,ret(A,q.i,1,60),q.t); print(c,f,lab,v['60'][2],' '.join(f"{h}:{x[0]:.0f}({x[1]:.0f})" for h,x in v.items()),f'| +1..60 {d[0]:.0f}({d[1]:.0f}) R2@1 {v["1"][3]} R2@60 {v["60"][3]}')
FZ['H3']=dict(zip(('fam','d','h','th','dir'),O['BTC_priceonly'][0][:5])); FZ['H4']=dict(zip(('fam','d','h','th','dir'),O['PAXG_priceonly'][0][:5]))
# H6 transfer
A=arr('BTC'); res=[]
for f in ('CPI+NFP','all'):
    _,m=rows('BTC',f); m=m[(m.t<SPLIT)&(m.t>='2018-07-01')].reset_index(drop=True); f1=ret(A,m.i,0,1)
    for h in (5,30):
        for th in (0,20):
            for sett in ('alts','PAXG'):
                X=[];Y=[];L1=[]
                for c in (['ETH','LTC','XRP','ADA','LINK','DOGE','SOL'] if sett=='alts' else ['PAXG']):
                    B=arr(c); r=ret(B,m.i,1,1+h); live=np.isfinite(B[0][np.clip(m.i-60*24*30,0,None)])&(B[4][m.i-600]>=0); r=np.where(live,r,np.nan); X.append(np.sign(f1)*r); Y.append(np.sign(f1)*r-fee(c)-slip(B,m.i,1,c)); L1.append(np.where(live,ret(B,m.i,0,1),np.nan))
                k=np.abs(f1)>th; g=cl(np.nanmean(X,0)[k],m.t[k]); n=cl(np.nanmean(Y,0)[k],m.t[k]); q=cl((np.sign(f1)*ret(A,m.i,1,1+h))[k],m.t[k]); l=np.nanmean(L1,0)[k]
                res.append((f,h,th,sett,n[2],g[0],g[1],n[0],n[1],n[0]/n[1],q[0],float(np.nansum(l*f1[k])/np.nansum(f1[k]**2))))
R=pd.DataFrame(res,columns='fam h th set n gross seg net se t btc_same beta1'.split()).sort_values('t',ascending=False); print(R.round(2).to_string()); O['H6']=R.round(2).values.tolist(); b=R.iloc[0]; FZ['H6']=dict(fam=b.fam,h=int(b.h),th=int(b.th),set=b.set)
# H5 nowcast
x=e[e.name=='core_cpi'][['day','t','a','f']].merge(e[e.name=='cpi'][['day','a','f']],on='day',suffixes=('c','h')); x=x[x.t>='2013-09'].merge(nowcast.cle(list(x[x.t>='2013-09'].day)),on='day')
x['gap']=(.5*(x.ncc-x.fc)+.25*(x.nc-x.fh))/.75; x['sur']=(.5*(x.ac-x.fc)+.25*(x.ah-x.fh))/.75; x['drift']=(.5*(x.ncc-x.ncc5)+.25*(x.nc-x.nc5))/.75
D=x[x.t<SPLIT]; print('nowcast age',x.ncc_age.describe().round(1).to_dict())
for a in ('gap','drift'):
    v=slope(D[a],D.sur,D.t); print(a,'->surprise',[round(float(z),3) for z in v],'sign hit',(np.sign(D[a])==np.sign(D.sur))[D.sur!=0].mean().round(2),(D.sur!=0).sum()); O[f'H5_{a}']=[float(z) for z in v]
vh=slope(D.nc-D.fh,D.ah-D.fh,D.t); vc=slope(D.ncc-D.fc,D.ac-D.fc,D.t); print('headline',np.round(vh,3),'core',np.round(vc,3)); O['H5_headline']=[float(z) for z in vh]; O['H5_core']=[float(z) for z in vc]
print('rmse nowcast vs survey headline',((D.nc-D.ah)**2).mean()**.5,((D.fh-D.ah)**2).mean()**.5,'core',((D.ncc-D.ac)**2).mean()**.5,((D.fc-D.ac)**2).mean()**.5)
q=D[D.t>='2017-08-20'].reset_index(drop=True); i=ix(q.t)
for sig in ('gap','gaph'):
    s=q.gap if sig=='gap' else q.nc-q.fh
    for a,b in ((-1440,-5),(-5,1),(-5,60),(-5,1440)):
        r=-np.sign(s)*ret(A,i,a,b); hot=regime(q.t); print(sig,a,b,'all',np.round(cl(r,q.t),1),'hot',np.round(cl(r[hot],q.t[hot]),1)); O[f'H5_{sig}_{a}_{b}']=[float(z) for z in cl(r,q.t)]
FZ['H5']=dict(sig='gap')
json.dump(O,open('out/design.json','w'),indent=0); json.dump(FZ,open('out/frozen_draft.json','w'),indent=1); print(json.dumps(FZ))
