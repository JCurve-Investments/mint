"""One look: January 2023 to June 2025, rules from out/frozen.json."""
from design3 import *; import nowcast
from scipy.stats import t as T
Z=json.load(open('out/frozen.json')); H={}; YR=2.5
def rec(k,x,co,t,d=''):
    q=np.isfinite(x); x,co,t=np.asarray(x)[q],np.asarray(co)[q],pd.DatetimeIndex(t)[q]; g=cl(x,t); n=cl(x-co,t); n2=cl(x-2*co,t); p=1-T.cdf(n[0]/n[1],len(x)-1)
    H[k]=dict(n=len(x),a_year=len(x)/YR,gross=g[0],gross_se=g[1],cost=float(co.mean()),net=n[0],net_se=n[1],net_double_cost=n2[0],hit=float((x>0).mean()),points_a_year=n[0]*len(x)/YR/100,points_se=n[1]*len(x)/YR/100,p=float(p)); print(k,d,{a:round(float(b),3) for a,b in H[k].items()})
def go(M=M):
    for k in ('H1','H1b','H2'):
        z=Z[k]; A,m=rows(z['asset'],z['fam'],M); m=m[m.t>=SPLIT].reset_index(drop=True); p=sgn(m,z['rule']).values*(m.s.abs()>z['th']).values; q=p!=0; r=ret(A,m.i,z['d'],z['d']+z['h']); rec(k,(p*r)[q],(fee(z['asset'])+slip(A,m.i,z['d'],z['asset']))[q],m.t[q])
    for k in ('H3','H4'):
        z=Z[k]; A,m=rows(z['asset'],z['fam']); m=m[m.t>=SPLIT].reset_index(drop=True); f1=ret(A,m.i,0,1); q=(np.abs(f1)>z['th'])&(f1!=0); r=z['dir']*np.sign(f1)*ret(A,m.i,z['d'],z['d']+z['h']); rec(k,r[q],(fee(z['asset'])+slip(A,m.i,z['d'],z['asset']))[q],m.t[q])
    A,m=rows('BTC','CPI'); m=m[m.t>=SPLIT].reset_index(drop=True)
    for k,mv in (('H8',20),('H8_any_move',1e-9)): q,x,co=confirmed('BTC',m,A,30,mv); rec(k,x[q],co[q],m.t[q])
    _,m=rows('BTC','CPI+NFP'); m=m[m.t>=SPLIT].reset_index(drop=True); f1=ret(A,m.i,0,1); X=[];Y=[]
    for c in ['ETH','LTC','XRP','ADA','LINK','DOGE','SOL']: B=arr(c); r=ret(B,m.i,1,31); X.append(np.sign(f1)*r); Y.append(fee(c)+slip(B,m.i,1,c))
    q=np.abs(f1)>20; rec('H6',np.mean(X,0)[q],np.mean(Y,0)[q],m.t[q]); H['H6']['btc_same']=float((np.sign(f1)*ret(A,m.i,1,31))[q].mean())
    H['H7']=stayout(SPLIT,pd.Timestamp('2025-06-30',tz='UTC'),A); print('H7',H['H7'])
    n=e[e.name=='core_cpi'][['day','t','a','f']].merge(e[e.name=='cpi'][['day','a','f']],on='day',suffixes=('c','h')); n=n[n.t>=SPLIT].reset_index(drop=True); n=n.merge(nowcast.cle(list(n.day)),on='day'); n['gap']=(.5*(n.ncc-n.fc)+.25*(n.nc-n.fh))/.75; n['sur']=(.5*(n.ac-n.fc)+.25*(n.ah-n.fh))/.75
    i=ix(n.t); rec('H5',-np.sign(n.gap).values*ret(A,i,-5,60),fee('BTC')+slip(A,i,-5,'BTC'),n.t); H['H5']['gap_to_surprise']=[float(v) for v in slope(n.gap,n.sur,n.t)]; print('gap->surprise',H['H5']['gap_to_surprise'],'headline',slope(n.nc-n.fh,n.ah-n.fh,n.t),'core',slope(n.ncc-n.fc,n.ac-n.fc,n.t))
    print('rmse nowcast/survey headline',((n.nc-n.ah)**2).mean()**.5,((n.fh-n.ah)**2).mean()**.5,'core',((n.ncc-n.ac)**2).mean()**.5,((n.fc-n.ac)**2).mean()**.5)
if __name__=='__main__':
    go(); ks=['H1','H1b','H2','H3','H4','H5','H6','H8']; ps={k:H[k]['p'] for k in ks}
    z=H['H7']; ps['H7']=float(1-T.cdf((-z['lost_return_pts']-z['cost_pts'])/z['se_pts'],80)); o=sorted(ps,key=ps.get); mx=0
    for j,k in enumerate(o): mx=max(mx,min(1,ps[k]*(len(o)-j))); H[k]['p']=ps[k]; H[k]['holm']=mx
    print({k:(round(ps[k],3),round(H[k]['holm'],3)) for k in o})
    H['speed']={}
    for c in ('BTC','PAXG','ETH'):
        A=arr(c)
        for f in ('CPI','NFP','claims','other'):
            _,m=rows(c,f); m=m[m.t>=SPLIT]
            for lab,q in (('2023-25',m),('cpi>3',m[m.hot]),('cpi<=3',m[~m.hot])):
                if len(q)<9: continue
                v={str(h):[round(float(x),2) for x in slope(q.s,ret(A,q.i,-1,h),q.t)] for h in (0,1,2,5,15,30,60,240,1440)}; H['speed'][f'{c}_{f}_{lab}']=v; d=slope(q.s,ret(A,q.i,1,60),q.t); print(c,f,lab,v['60'][2],' '.join(f"{h}:{x[0]:.0f}({x[1]:.0f})" for h,x in v.items()),f'| +1..60 {d[0]:.0f}({d[1]:.0f}) R2@1 {v["1"][3]}')
    F=fed(); D=F[F.t>=SPLIT].reset_index(drop=True); i=ix(D.t); s=D.pc1/F[F.t<SPLIT].pc1.std()
    for c in ('BTC','PAXG'):
        B=arr(c); v={h:[float(z) for z in slope(s,ret(B,i,-1,h),D.t)] for h in (0,1,2,5,15,30,60,240,1440)}; H['speed'][c+'_fed']=v; print('Fed',c,' '.join(f"{h}:{x[0]:.0f}({x[1]:.0f})" for h,x in v.items()),len(D))
        for h in (30,240,1440): a=cl(-np.sign(s)*ret(B,i,21,21+h),D.t); b=cl(np.sign(ret(B,i,0,1))*ret(B,i,1,1+h),D.t); H[f'fed_{c}_{h}']=[*map(float,a),*map(float,b)]; print('  +21 hold',h,np.round(a,1),'price only',np.round(b,1))
    json.dump(H,open('out/holdout.json','w'),indent=0)
