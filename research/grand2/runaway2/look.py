"""The single look. usage: look.py a|b"""
import sys
if sys.argv[1]=='a':
    from opt import *
    A,Z='2025-03-01','2025-06-30';X=data(A,Z);HS={c:np.array(h) for c,h in json.load(open(OUT+'halfspread.json')).items()};O={}
    def T(d,e,fl=.005,sell=False,mu=1,cap=CAP):
        R=[]
        for c,(x,st) in X.items(): q=fills(x,d,sell);q=q[q.fair>=fl];R.append(outcomes(x,q,HS[c],st,e,sell,mu,cap))
        return pd.concat(R,ignore_index=True)
    r=T(.5,'X5');o,s=stat(r,A,Z,'REGISTERED A');o2,_=stat(T(.5,'X5',mu=2),A,Z,'  double cost');O['A']=o;O['A x2']=o2;r.to_parquet(RUN+'a_look.parquet');s.rename('a_options_usd').to_csv(RUN+'a_daily.csv')
    print('PASS' if o['p']<.025 and o2['usd_year']>0 and o['no5']>0 else 'FAIL')
    for fl in(0,.005):
        for d in(.2,.3,.5):
            for e in('X5','XE'): O[f'bid {d} {e} floor {fl}']=stat(T(d,e,fl),A,Z,f'bid {d} {e} floor {fl}')[0]
    for d in(.3,.5,1.):
        for e in('X5','XE'): O[f'offer {d} {e}']=stat(T(d,e,.005,True),A,Z,f'SELLING offer {d} {e}')[0]
    for c in(500,10000,50000): O[f'cap {c}']=stat(T(.5,'X5',cap=c),A,Z,f'cap ${c}')[0]
    for c in('BTC','ETH'): stat(r[r.cur==c],A,Z,c)
    json.dump(O,open(OUT+'a_look.json','w'),indent=1,default=float)
    pd.set_option('display.width',220);r['when']=pd.to_datetime(r.ts,unit='ms');r['min']=(r.tx-r.ts)/6e4;print(r.sort_values('pnl')[['when','name','P','mark','print','n','prem','pnl','min','delta']].iloc[list(range(5))+list(range(-10,0))])
else:
    from thin import *
    from concurrent.futures import ProcessPoolExecutor
    A,Z='2024-01-01','2025-06-30';ms=[str(p) for p in pd.period_range('2024-01','2025-06',freq='M')];O={}
    with ProcessPoolExecutor(3) as ex:
        def go(calm): return pd.concat(ex.map(month,ms*2,[CO]*36,['c_']*18+['e_']*18,[calm]*36),ignore_index=True)
        R=go(.03);R.to_parquet(RUN+'b_look.parquet');r=cap(R[(R.depth==.08)&(R.form==1)]);o,s=stat(r,net(r),A,Z,'REGISTERED B');o2,_=stat(r,net(r,2),A,Z,'  double cost');O['B']=o;O['B x2']=o2;r.to_parquet(RUN+'b_look_reg.parquet');s.rename('b_thin_pairs').to_csv(RUN+'b_daily.csv')
        print('PASS' if o['p']<.025 and o2['pts']>0 and o['no5']>0 else 'FAIL')
        q=r[~r.soon];O['B no gate soon']=stat(q,net(q),A,Z,'  no gate within 15 min after')[0];O['random']=stat(r,r.rnd-2*(.001+r.h),A,Z,'  random times')[0]
        for d,f in CO:
            q=cap(R[(R.depth==d)&(R.form==f)])
            for mu in(1,2): O[f'calm {d} {f} x{mu}']=stat(q,net(q,mu),A,Z,f'calm depth {d} form {f} x{mu}')[0]
        Q=go(None);Q.to_parquet(RUN+'b_look_nocalm.parquet')
        for d,f in CO: q=cap(Q[(Q.depth==d)&(Q.form==f)]);O[f'no remedy {d} {f}']=stat(q,net(q),A,Z,f'no remedy depth {d} form {f}')[0]
    json.dump(O,open(OUT+'b_look.json','w'),indent=1,default=float)
