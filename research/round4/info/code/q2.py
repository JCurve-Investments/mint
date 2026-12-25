"""Question 2: thin or lopsided books and big losses on the next day, 40 coins. usage: q2.py"""
from lg import *
O={};S=[s for s in UNI['depth'] if os.path.exists(D+f'dep/{s}.parquet')];W=panel(S+['BTCUSDT']);C,Op,Lo,V=W['c'],W['o'],W['l'],W['qv'];day=np.arange((C.index.min()+23)//24+1,END//24)   # day d starts at hour 24d
c=np.log(C.reindex(day*24-1));c.index=day;ho=lambda X,k:X.reindex(day*24+k).set_axis(day);r=c.diff().clip(-.8,.8);sd=r.rolling(20,min_periods=15).std();qv=V.rolling(24,min_periods=20).sum().reindex(day*24-1).set_axis(day);med=r.drop(columns='BTCUSDT').median(axis=1)
def lows(k,h): return np.log(Lo).rolling(h,min_periods=h).min().reindex(day*24+k+h-1).set_axis(day)
F=[]
for s in S:
    d=pd.read_parquet(D+f'dep/{s}.parquet');d=d[~d.index.duplicated()].sort_index();h=d.groupby(d.index//12).mean();assert d.index.max()*300<END*3600
    lb=np.log(h.b5.reindex(np.arange(h.index.min(),END)));b6=lb.rolling(6,min_periods=3).mean().reindex(day*24-1).values;m30=lb.rolling(720,min_periods=300).median().reindex(day*24-1).values;im=((h.b2-h.a2)/(h.b2+h.a2)).reindex(day*24-1).values;im5=((h.b5-h.a5)/(h.b5+h.a5)).reindex(day*24-1).values
    e1=np.log(ho(Op,1)[s]);x=pd.DataFrame(dict(d=day,s=s,sdu=sd[s].values,lsd=np.log(sd[s]).values,v5=np.log(r[s].rolling(5).std()/sd[s]).values,vr=np.log(qv[s]/qv[s].rolling(30,min_periods=15).median()).values,lq=np.log(qv[s]).values,r1=(r[s]/sd[s]).values,r7=((c[s]-c[s].shift(7))/sd[s]/7**.5).values,msd=np.log(med.rolling(10).std()).values,btc=r.BTCUSDT.values,thin=b6-m30,size=b6-np.log(qv[s].rolling(7,min_periods=4).mean()).values,imb=im,imb5=im5,on=(c[s]>c[s].shift(21)).values))
    for k,nm in((1,''),(0,'0')):
        x['low'+nm]=(lows(k,24)[s]-np.log(ho(Op,k)[s])).values
    x['big']=(x.low<-2*x.sdu).astype(float).where(x.low.notna());x['big0']=(x.low0<-2*x.sdu).astype(float).where(x.low0.notna());x['nxt']=np.expm1(np.log(ho(Op,25)[s])-e1).values;x['move']=np.log((-x.low/x.sdu).clip(lower=.01));F.append(x)
x=pd.concat(F);x=x[x.d>=19360].replace([np.inf,-np.inf],np.nan).dropna().sort_values(['d','s']).reset_index(drop=True);dn=lambda t:pd.Timestamp(t).value//86400*10**-9;dn=lambda t:(pd.Timestamp(t)-pd.Timestamp('1970-01-01')).days
B=['lsd','v5','vr','lq','r1','r7','msd','btc'];CC=['thin','size','imb'];f=dn('2023-10-01');print(len(x),x.s.nunique(),x.d.nunique(),x.big.mean())
def go(tag,q,y='big',cc=CC): O[tag],p0,p1=compare(q,B,cc,y,f,3,1);print(tag,{k:(round(v,3) if isinstance(v,float) else v) for k,v in O[tag].items()},flush=True);return p0,p1
p0,p1=go('main',x);O['money needs trend']=int(x.on.sum())
for a in CC: go('only '+a,x,cc=[a])
go('no delay',x,'big0')
q=x[x.on].copy();q['P0']=p0[x.on.values];q['P1']=p1[x.on.values];O['money']=money(q,q.P0.values,q.P1.values,'nxt',.001);print(O['money'])
# plain look: chance of a big loss by fifth of the clue, inside fifths of the baseline chance
g=x.assign(p0=p0).dropna();g['a']=pd.qcut(g.p0,5,labels=False);g['b']=g.groupby('a').thin.transform(lambda v:pd.qcut(v,5,labels=False));t=g.groupby('b').big.mean();O['big loss by fifth of thin (1 = thinnest)']=t.round(4).tolist();g['b']=g.groupby('a').imb.transform(lambda v:pd.qcut(v,5,labels=False));O['by fifth of bids less asks (1 = fewest bids)']=g.groupby('b').big.mean().round(4).tolist();g['b']=g.groupby('a')['size'].transform(lambda v:pd.qcut(v,5,labels=False));O['by fifth of book over volume']=g.groupby('b').big.mean().round(4).tolist()
Xb=lambda q:np.c_[tuple(rk(q[k]) for k in B)]
for y in('move','nxt'):
    v=x[y] if y=='move' else x.nxt/x.sdu
    for a in CC: b,s,t,n,k=cl(np.c_[rk(x[a]),Xb(x)],v.values,x.d.values);O[f'slope of {y} on {a}']=dict(slope=b[0],err=s[0],t=t[0]);print(y,a,round(b[0],3),round(s[0],3))
rs=np.random.default_rng(0);z=x.copy();dd=np.sort(x.d.unique());mp=dict(zip(dd,np.roll(dd,200)));k=x.set_index(['d','s'])[CC];z[CC]=k.reindex(pd.MultiIndex.from_arrays([x.d.map(mp),x.s])).values;z=z.dropna().reset_index(drop=True);go('moved clue',z);z=x.copy();z['pl']=rs.normal(size=len(x))+.25*(x.big-x.big.mean())/x.big.std();go('planted',z,cc=['pl'])
O['main_p']=sf(O['main']['t']);save('q2.json',O);print({k:v for k,v in O.items() if 'fifth' in k})
