import sys,os,json;sys.dont_write_bytecode=True;os.environ['E8_RAW']='/tmp/e8/raw';sys.path.insert(0,'/home/user/mint/research/refine/bench')
from dd import *
from hlp import ser,D
OUT='/home/user/mint/research/round4/income_crypto/out/';O='/tmp/e8/raw/r4_income_crypto/'
M=real();E=pd.Timestamp('2025-06-30');c=pd.Series(np.maximum(M.ir,0),M.days)
p=pd.read_parquet('/tmp/e8/raw/income/perp.parquet');p['date']=pd.to_datetime(p.date);assert p.date.max()<=E
W=p.pivot_table(index='date',columns='s',values='c');q=p.pivot_table(index='date',columns='s',values='qv');r=W.pct_change(fill_method=None);r=r[r.abs()<3]
alt=r.where(q.shift(1)>5e6).drop(columns=['BTCUSDT']).mean(axis=1);btc=r.BTCUSDT
bm=btc.abs()
def tab(k,q='allTime'):
    a=ser(k,q);x=pd.DataFrame(dict(d=a.pnl.diff(),av0=a.av.shift(1),av1=a.av,t0=a.index.to_series().shift(1),t1=a.index)).iloc[1:];x['days']=(x.t1-x.t0).dt.total_seconds()/86400;x=x[x.days>.5]
    # value stamps are near midnight UTC: a stamp at 23:59 belongs to that day's close, so days t0.date+1 .. t1.date
    for n,s in(('btc',btc),('alt',alt),('abtc',bm),('rf',c)): x[n]=[s[(s.index>a.normalize()-pd.Timedelta(days=0 if a.hour<12 else 0))&(s.index<=b.normalize())].sum() for a,b in zip(x.t0,x.t1)]
    return x
def yr(v,days,n=None):
    """yearly mean and error: blocks of about 91 days"""
    v=np.asarray(v);g=(np.cumsum(days)/91.25).astype(int);y=v.sum()/days.sum()*365;b=pd.DataFrame(dict(v=v,d=days,g=g)).groupby('g').sum();b=b[b.d>40];u=(b.v-y/365*b.d);k=len(b);return 100*y,100*365/days.sum()*np.sqrt((u**2).sum()*k/(k-1)),k
if __name__=='__main__':
    R={};H=tab('HLP');H=H[(H.t0>='2023-07-01')&(H.av0>1e5)].copy();H['ret']=H.d/H.av0;H['ex']=H.ret-H.rf;dy=H.days.values
    m,s,k=yr(H.ex,dy);from scipy.stats import t as T;R['main']=dict(extra=m,se=s,blocks=k,p=float(T.sf(m/s,k-1)),n=len(H),swing=float(100*np.std(H.ex/np.sqrt(dy))*365**.5));print('HLP extra',R['main'])
    e2=100*H.ex.sum()/dy.sum()*365;iid=100*365/dy.sum()*np.sqrt((((H.ex/dy-H.ex.sum()/dy.sum())*dy)**2).sum());print('error from intervals',iid);R['se_iid']=iid
    for a,b in(('2023-07','2023-12'),('2024-01','2024-06'),('2024-07','2024-12'),('2025-01','2025-06')):
        h=H[(H.t1>=a)&(H.t1<pd.Timestamp(b)+pd.offsets.MonthEnd(1)+pd.Timedelta(days=1))];z=100*h.ex.sum()/h.days.sum()*365;R[f'{a}..{b}']=dict(extra=z,av_m=h.av0.mean()/1e6,pnl_m=h.d.sum()/1e6);print(a,b,'extra %.1f'%z,'avg value m %.0f'%(h.av0.mean()/1e6),'profit m %.1f'%(h.d.sum()/1e6))
    for a,b in(('2023-07-01','2024-07-01'),('2024-07-01','2025-07-01')):
        h=H[(H.t1>=a)&(H.t1<b)];w=yr(h.ex.values,h.days.values);print('year',a,w,'dollar-weighted',100*h.d.sum()/(h.av0*h.days).sum()*365);R['year '+a]=w;R['dollar_weighted '+a]=100*h.d.sum()/(h.av0*h.days).sum()*365
    j=H.ex.nlargest(3).index;print('no best 3',100*H.ex.drop(j).sum()/dy.sum()*365);R['no_best3']=100*H.ex.drop(j).sum()/dy.sum()*365
    print(H.nsmallest(5,'ret')[['t0','t1','ret','btc','alt','av0']].to_string());print(H.nlargest(5,'ret')[['t0','t1','ret','btc','alt','av0']].to_string())
    import numpy.linalg as L
    def reg(y,X,w=None):
        X=np.column_stack([dy]+X);b=L.lstsq(X,y,rcond=None)[0];u=y-X@b;V=L.inv(X.T@X);S=V@(X.T*u**2@X)@V;return b,np.sqrt(np.diag(S)),1-u.var()/y.var()
    for nm,X in(('btc',[H.btc]),('btc alt',[H.btc,H.alt]),('btc alt |alt| ',[H.btc,H.alt,H.alt.abs()])):
        b,s,r2=reg(H.ex.values,X);b=b.copy();s=s.copy();b[0]*=36500;s[0]*=36500;print(nm,'alpha/yr',b.round(3),s.round(3),'R2 %.2f'%r2);R['reg '+nm]=[b.tolist(),s.tolist(),r2]
    # decomposition in dollars
    tot=H.d.sum();S={}
    for k in('A','B','Liq','Liq2'):
        z=tab(k);z=z[z.t0>='2023-07-01'];S[k]=z.d.sum()/1e6
    print('profit m$ total',tot/1e6,S,'rest',tot/1e6-sum(S.values()));R['dollars']=dict(total=tot/1e6,**S,rest=tot/1e6-sum(S.values()))
    hp=ser('HLP','perpAllTime');print('perp only pnl',hp.pnl.iloc[[0,-1]].tolist(),hp.index[[0,-1]].tolist())
    for y0,y1 in(('2023-07','2024-07'),('2024-07','2025-07')):
        o={}
        for k in('HLP','A','B','Liq'):
            a=ser(k);v=np.interp([pd.Timestamp(y0).value/1e6,min(pd.Timestamp(y1).value/1e6,a.t.max())],a.t,a.pnl);o[k]=round((v[1]-v[0])/1e6,2)
        print(y0,o);R['dollars '+y0]=o
    # MINT link
    cd=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True)
    for k in('Refined Best MINT','Refined CORE','Full trend + crash orders'):
        z=[cd[k][(cd.index>a.normalize())&(cd.index<=b.normalize())].sum() for a,b in zip(H.t0,H.t1)];R['link '+k]=float(np.corrcoef(np.array(z)/dy**.5,H.ex/dy**.5)[0,1]);print('link',k,R['link '+k])
    H.to_csv(O+'hlp_tab.csv');json.dump(clean(R),open(OUT+'t1.json','w'),indent=1)
    # control: planted 0 and planted 10% on resampled noise
    rg=np.random.default_rng(1);z=(H.ex/np.sqrt(dy)).values;z=z-z.mean();rej={0:0,.05:0,.1:0}
    for i in range(1000):
        for a in rej:
            y=rg.choice(z,len(z))*np.sqrt(dy)+a*dy/365;m,s,k=yr(y,dy);rej[a]+=T.sf(m/s,k-1)<.05
    print('share found at 5%',{a:v/1000 for a,v in rej.items()})
