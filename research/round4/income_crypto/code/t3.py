from t2 import *
import urllib.request
def dv(k):
    f=O+f'dvol_{k}.csv'
    if not os.path.exists(f):
        e=1751327999000;R=[]
        while e:
            j=json.loads(urllib.request.urlopen(f'https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={k}&start_timestamp=1609459200000&end_timestamp={e}&resolution=1D',timeout=60).read())['result'];R+=j['data'];e=j.get('continuation')
        pd.DataFrame(R,columns=['t','o','h','l','c']).drop_duplicates('t').sort_values('t').to_csv(f,index=False)
    d=pd.read_csv(f);assert d.t.max()<1751328000000;d.index=pd.to_datetime(d.t,unit='ms');return d.c
def book(k,less=2.,cap=2.,H=30,shuffle=None):
    v=dv(k);x=C[C.s==k+'USDT'].set_index('date').c;d=v.index.intersection(x.index);d=pd.date_range(d[0],d[-1]);v=v.reindex(d).ffill();r2=np.log(x).diff().reindex(d).fillna(0).values**2*365*1e4;V=v.values;n=len(d);P_=np.zeros(n);one=[]
    K_=V-less
    if shuffle is not None: K_=shuffle.permutation(K_)
    for i in range(n-1):
        K=K_[i];ac=0.;prev=0.;m0=None
        for j in range(1,min(H,n-1-i)+1):
            ac+=r2[i+j]/H;va=ac+(H-j)/H*V[i+j]**2;m=max((K*K-va)/(2*K),-(cap*cap-1)*K/2);m=m if j<H else max((K*K-ac)/(2*K),-(cap*cap-1)*K/2);P_[i+j]+=(m-prev)/H/100;prev=m
        if i+H<n: one.append((d[i],prev,K,ac**.5))
    return pd.Series(P_,d),pd.DataFrame(one,columns=['d','pay','K','rv']).set_index('d')
def st1(s,L=91):
    n=len(s)//L;v=s.values[-n*L:].reshape(n,L).mean(1);return dict(mean_yr=float(36500*s.mean()),se=float(36500*v.std(ddof=1)/n**.5),sharpe=float(s.mean()/s.std()*365**.5),worst_day=float(100*s.min()))
if __name__=='__main__':
    R={};B={};mb=account(M,mint(M));c0=rf(M)
    cd=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True)
    def tom(s,base=mb):
        i=s.index.intersection(base.index);b=base[i];z=s[i];k=.2*b.std()/z.std();f=fair(b+k*z,b,c0,B=2000);g,e=f['equal_vol_gain_pts'],f['equal_vol_se'];return dict(gain=g,se=e,p=float(T.sf(g/e,len(i)//91-1)),link=float(np.corrcoef(b,z)[0,1]),link_month=float(np.corrcoef(b.resample('ME').sum(),z.resample('ME').sum())[0,1]),k=float(k),fall=f['typical_fall_equal_vol'])
    for k in('BTC','ETH'):
        s,o=book(k);B[k]=s;print(k,s.index[0],'strike %.1f realised %.1f'%(o.K.mean(),o.rv.mean()),'won',(o.pay>0).mean(),'worst',o.pay.min(),st1(s));R[k]=st1(s)|dict(strike=o.K.mean(),realised=o.rv.mean(),won=float((o.pay>0).mean()),worst=o.pay.min(),mint=tom(s),since2023=st1(s['2023':]),mint23=tom(s['2023':]),years={y:float(36500*s[str(y)].mean()) for y in range(2021,2026)});print('  ',R[k]['mint'],R[k]['since2023'],R[k]['years'])
    a=pd.concat(B,axis=1).dropna().mean(axis=1);R['both']=st1(a)|dict(mint=tom(a),since2023=st1(a['2023':]),mint23=tom(a['2023':]));print('MAIN',R['both'])
    for nm,kw in(('double cost',dict(less=4.)),('no cost',dict(less=0.)),('cap 1.5',dict(cap=1.5))): q=pd.concat({k:book(k,**kw)[0] for k in B},axis=1).dropna().mean(axis=1);R[nm]=st1(q)|dict(mint=tom(q));print(nm,R[nm])
    # MINT's worst months and the link with its losing kind of market
    i=a.index.intersection(mb.index);m=mb[i].resample('ME').sum();z=a[i].resample('ME').sum();w=m.nsmallest(12).index;print('in the 12 worst MINT months mean pay %.3f all %.3f'%(z[w].mean(),z.mean()));R['worst12']=[float(z[w].mean()),float(z.mean())]
    rg=np.random.default_rng(3);sh=[st1(pd.concat({k:book(k,shuffle=rg)[0] for k in B},axis=1).dropna().mean(axis=1))['sharpe'] for _ in range(3)];print('strikes shuffled in time sharpe',sh)
    a.to_csv(O+'t3.csv');json.dump(clean(R),open(OUT+'t3.json','w'),indent=1,default=float)
