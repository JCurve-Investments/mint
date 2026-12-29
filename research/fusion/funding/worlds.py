"""Two homes in the 26 training markets, own seeds. Errors between markets."""
from lib import *; from lib import _in3; import pg,time
calendar(CAL); run.DT=DT; R=[]; t0=time.time(); H=40; FU=[]; EV=0
for h in range(H):
    for wd in pg.WORLDS:
        N,x=pg.make(wd,h,26001,1.5); FU.append(N.fund[S0:].mean()); EV+=bool(x["ev"]); ho=N.ir[S0:]
        for a2 in(0,1):
            s=dict(HD=1.,F1=1.) if a2 else {}; r,_=one3(N,x,'6',s,{}); I=_in3(N,x,VER['6']|s,{}); f,W,G=funds(N,I,a2,x=x)
            if x['hurt'] is not None: f=f-(x['hurt']-1)*(f-funds(N,I,a2,x=x|dict(mult=2*x['mult']))[0])
            if x['ev']: f=f.copy(); f[int(x['ev']['ev'])//24]-=.1*float(x['ev']['evK'])
            t,_,_=two(r[S0:],f[S0:]); y0=r[S0:] if not a2 else y0
            for n,z in(('Full Trend',r[S0:]),('All funds',f[S0:]),('Two homes',t)): R.append((wd,h,n+(' gentler' if a2 else ''),cagr(z),fall(z),(z-ho).std()*1910.5))
            if not a2:
                for k in np.arange(.3,1.21,.05): z=scaled(y0,ho,k); R.append((wd,h,f'k{k:.2f}',cagr(z),fall(z),(z-ho).std()*1910.5))
    if time.time()-t0>900: break
print("mean funding",np.mean(FU),"histories with exchange event",EV,len(FU)); print("histories",h+1,round(time.time()-t0)); D=pd.DataFrame(R,columns='w h n ret fall sw'.split()); D.to_csv(OUTF+'worlds.csv',index=False,float_format='%.4f')
g=D.groupby(['w','n']).agg(ret=('ret','mean'),fall=('fall','median'),sw=('sw','mean')).unstack('n'); K=[c for c in g.ret.columns if c[0]=='k']; kv=np.array([float(c[1:]) for c in K]); o=[]
for n in('Full Trend','All funds','Two homes','Full Trend gentler','All funds gentler','Two homes gentler'):
    df=[];ds=[]
    for w in g.index: 
        F_=np.maximum.accumulate(g.fall.loc[w,K].values); r=g.ret.loc[w,K].values; k1=np.interp(g.fall.loc[w,n],F_,kv); k2=np.interp(g.sw.loc[w,n],g.sw.loc[w,K].values,kv); df.append(g.ret.loc[w,n]-np.interp(k1,kv,r)); ds.append(g.ret.loc[w,n]-np.interp(k2,kv,r))
    e=lambda z:np.std(z,ddof=1)/len(z)**.5; o.append((n,g.ret[n].mean(),g.fall[n].mean(),g.sw[n].mean(),np.mean(df),e(df),np.mean(ds),e(ds),np.mean((g.ret[n]-g.ret['Full Trend'])),e(g.ret[n]-g.ret['Full Trend'])))
print(pd.DataFrame(o,columns='form ret typfall swing same_fall err same_swing err raw_less_FT err'.split()).round(2).to_string())
