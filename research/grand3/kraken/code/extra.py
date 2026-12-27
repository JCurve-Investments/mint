"""NOT REGISTERED. (a) venues after fees for $10,000 and $100,000; (b) C against R1 at equal worst fall; the hole of pairs Kraken took down; pairs left out."""
from ana import *
K=pd.read_parquet(D+'fills.parquet');W_=pd.read_parquet(D+'fills_own.parquet');CB=pd.read_parquet(D+'fills_cb.parquet');BK=pd.read_parquet(D+'fills_bin.parquet');O={};D60=set(J['gate'])
bc=lambda r:np.where(r.taker,.005,.0035)
def fac(all_,S,f,c): a=all_[all_.form==f];z=on(a,S);return (a.w*(a.raw-c)).sum()/(z.w*(z.raw-c)).sum()
print('== a. venues, points a year (error by episode) and dollars');alld=sorted(set(W_.date.dt.strftime('%Y-%m-%d')))
for acc in(1e4,1e5):
    for f in('C','R1','base'):
        z=W_[W_.form==f]
        for s,n in(('b','Binance pairs 1-100'),('c','Binance pairs 101-250')):
            r=z[z.set==s];u=np.minimum(1,.5*r.usd/(acc*r.w));e=epi(r,r.w*u*(r.raw-bc(r)),alld,2000);O[f'{acc:.0f} {f} {n}']=[e['sum']/YR,e['se']/YR];r2=r[r.date>='2022'];O[f'{acc:.0f} {f} {n} since 2022']=[100*float((r2.w*(r2.raw-bc(r2))).sum())/3.5]
        r=K[K.form==f];u=np.minimum(1,r.below/(acc*r.w))
        for n,cc in(('Kraken .40/.80',np.where(r.taker,.016,.012)),('Kraken .30/.60',np.where(r.taker,.012,.009))): e=epi(r,r.w*u*(r.raw-cc),days,2000);q=fac(BK,DS,f,.012);O[f'{acc:.0f} {f} {n}']=[e['sum']*q/YR,e['se']*q/YR]
        r=CB[CB.form==f];u=np.minimum(1,.5*r.usd/(acc*r.w));q=fac(W_[W_.set=='b'],D60,f,.012)
        for n,(a,b) in {'Coinbase .60/1.20':(.006,.012),'Coinbase .40/.60':(.004,.006)}.items(): cc=np.where(r.taker,b,a)+b+.0015;e=epi(r,r.w*u*(r.raw-cc),sorted(D60),2000);O[f'{acc:.0f} {f} {n}']=[e['sum']*q/YR,e['se']*q/YR]
for k,v in O.items(): print(k,[round(float(x),2) for x in v])
print('== b. equal worst fall')
def line(r,c,w=1.): return pd.DataFrame(dict(t=r.t.values,path=r.path.values,w=r.w.values*w,date=r.date.values,v=r.w.values*w*(r.raw.values-c)))
def eq(name,parts,dd_):
    X={f:pd.concat([line(r[r.form==f],c(r[r.form==f]),w) for r,c,w in parts]) for f in('C','R1','R1f')};o={}
    for f in('R1','R1f'):
        a,b=dd(X['C'],X['C'].v.values),dd(X[f],X[f].v.values);q=a/b
        for l,h in(('equal size',1.),('equal worst fall',q)):
            z=pd.concat([X['C'],X[f]]);e=epi(z,np.r_[X['C'].v.values,-h*X[f].v.values],dd_,20000);o[f'{f} {l}']=dict(C=100*X['C'].v.sum()/YR,rival=100*h*X[f].v.sum()/YR,fallC=a,fall_rival=b*h,diff=e['sum']/YR,se=e['se']/YR,t=e['t'],p=e['p'],n=e['episodes']);print(name,f,l,{k:round(float(v),3) for k,v in o[f'{f} {l}'].items()})
    O['eq '+name]=o
k12=lambda r:np.where(r.taker,.016,.012);b1,c1=W_[W_.set=='b'],W_[W_.set=='c'];sh=K.copy();sh['w']=sh.w
eq('Kraken finished days',[(K,k12,1)],days);eq('Binance 1-100 all days',[(b1,bc,1)],alld);eq('Binance 101-250 all days',[(c1,bc,1)],alld)
eq('Binance lists and Kraken, a third each, finished days',[(on(b1),bc,1/3),(on(c1),bc,1/3),(K,k12,1/3)],days);eq('Binance all days, half each list',[(b1,bc,.5),(c1,bc,.5)],alld)
print('== hole: coins once on Kraken whose USD pair no longer answers (list from memory), on Binance');GONE=[x+'USDT' for x in 'EOS MATIC FTM MKR WAVES REP ANT UST RNDR'.split()]
U=json.load(open('../out/universe.json'));NM=json.load(open('../out/names.json'));from eng import bin_name
z=on(b1,D60);here=[s in {bin_name(NM[k],str(d)[:7]) for k in U[str(d)[:7]]} for s,d in zip(z.sym,z.date)]
for f in('C','R1'):
    for n,m in(('gone',z.sym.isin(GONE).values),('in our 30',np.array(here))): y=z[m&(z.form==f).values];print(f,n,len(y),'raw',round(100*y.raw.mean(),2),'sum',round(100*(y.w*(y.raw-.012)).sum(),2));O[f'hole {f} {n}']=[len(y),100*float(y.raw.mean())]
json.dump(O,open('../out/extra.json','w'),indent=1,default=float)
