"""CORE, GROWTH, full trend + crash orders from raw prices; crash orders, fund reserve and insurance fund are SAVED series (grand3/portfolio/out/daily.csv)."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/round4/plan/code'); from eng import *
def ny():
    """Bitcoin at 15:00 (decision) and 16:00 New York (fill), calendar days"""
    x=hourly().close; x.index=(x.index+pd.Timedelta('1h')).tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); f=lambda h:x[x.index.hour==h].pipe(lambda s:s.set_axis(s.index.normalize())).pipe(lambda s:s[~s.index.duplicated()]).reindex(DAYS).ffill().bfill(); return f(15),f(16)
def fundtrend(ma=True,mode=0,refined_=True):
    """half Bitcoin fund, half gold fund at New York hours. Daily returns (day = New York close to close) of full-size trend, size of the Bitcoin and the gold part, idle Bitcoin money"""
    d,f=ny(); g=gold('fund'); ses=DAYS.isin(g.index); tb=bill().reindex(DAYS).values; v=pd.Series(evol(d.values),DAYS).values; s=(d>d.shift(30)).values; m=d.rolling(200).mean().values; G,gv=gold_size(g); gp=g.reindex(DAYS).ffill().bfill().values; fp=f.values
    n=len(DAYS); E=1.; b=gd=0.; h=0.; e=k=1.; pl=False; o=np.zeros(n); W=np.zeros(n); Gz=np.zeros(n); lg=0.; dv=d.values
    for i in range(n):
        e0=E
        if i: rb=fp[i]/fp[i-1]-1; rg=gp[i]/gp[i-1]-1; idle=E-b-gd; E+=b*rb+gd*rg+idle*tb[i]/365-b*.0025/365-gd*(.001 if refined_ else .004)/365; b*=1+rb; gd*=1+rg; e*=1+h*rb; k=max(k,e)
        W[i]=b/E; Gz[i]=gd/E
        if ses[i] and i>=30:
            lo=bool(ma and m[i]==m[i] and dv[i]<m[i]); w=0. if not s[i] else min(min(.4/(v[i]*365**.5),1)*(.5 if e<.85*k else 1)*(.5 if lo else 1),.85); old=h
            if abs(w-h)>.2 or (w==0 and h>0) or (ma and lo!=pl and w!=h) or (mode and h==0 and w>0): h=w
            pl=lo; t=.5*h*E-b
            if h!=old or abs(t)>(.02 if refined_ else 0)*E: E-=abs(t)*(.0005+.0003+.02*v[i]); b+=t
            z=G.values[i]; t=.5*z*E-gd
            if z!=lg or abs(t)>(.02 if refined_ else 0)*E: E-=abs(t)*((.0005 if refined_ else .0025)+.0007+.02*gv.values[i]); gd+=t; lg=z
        o[i]=E/e0-1
    return pd.Series(o,DAYS),W,Gz
if __name__=='__main__':
    S=pd.read_parquet('/tmp/run/plan/series.parquet'); D=pd.read_csv(REP+'grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True); D=cut(D); tb=bill().reindex(DAYS); T_=tb/365
    cr,re,sh=[D[c] for c in('crash orders cautious','fund reserve cautious','SHRIX cautious')]; ix=D.index
    for n,x in(('crash',cr),('reserve',re),('insurance',sh),('T-bills',D['T-bills'])): print(n,'a year %.2f'%(36500*x.mean()),'days',len(x),x.index[0],x.index[-1],'fall %.2f'%fall(x))
    print('T-bill check',36500*(D['T-bills']-T_.reindex(ix)).abs().max())
    ft,W,Gz=fundtrend(); fo,_,_=fundtrend(refined_=False); t=T_.reindex(ix); idle=.5-pd.Series(W,DAYS).reindex(ix)
    R={}; R['MINT original']=S['MINT|fund|3%|record']; R['MINT refined']=S['MINT|fund|3%|refined']; m2=S['MINT+200|fund|3%|refined']; m1=S['MINT+200|fund|3%|record']
    R['GROWTH original']=.9*m1.reindex(ix)+cr; R['GROWTH refined']=.9*m2.reindex(ix)+cr; R['full trend + crash']=m2.reindex(ix)+cr-.1*D['T-bills']; R['60% refined MINT+200']=.6*m2.reindex(ix)+.4*t
    for nm,x in(('CORE original',fo),('CORE refined',ft)): R[nm]=.6*x.reindex(ix)+.2*re+.1*sh+cr
    R['CORE refined, no insurance']=.6*ft.reindex(ix)+.2*re+.1*t+cr; R['fund trend 100%']=ft
    F=pd.read_csv(REP+'refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True); F=cut(F); M=dict(zip(['MINT original','MINT refined','CORE original','CORE refined','GROWTH original','GROWTH refined','full trend + crash','CORE refined, no insurance','60% refined MINT+200'],F.columns))
    out={}
    for k,x in R.items():
        y=x[A:B_]; j=''; 
        if k in M: z=F[M[k]][A:B_]; c=y.index.intersection(z.index); j=f'published {growth(z):6.2f} / {fall(z):5.2f}   gap {growth(y)-growth(z):+.2f} / {fall(y)-fall(z):+.2f}   daily link {np.corrcoef(y[c],z[c])[0,1]:.4f}'; out[k]=[round(float(q),2) for q in(growth(y),fall(y),growth(z),fall(z),np.corrcoef(y[c],z[c])[0,1])]
        print(f'{k:28s} {growth(y):6.2f} / {fall(y):5.2f}   {j}')
    import json; json.dump(out,open(OUT+'past.json','w'),indent=1); pd.DataFrame(R).to_parquet('/tmp/run/plan/cand.parquet'); pd.DataFrame(dict(ft=ft,W=W,G=Gz),DAYS).to_parquet('/tmp/run/plan/core.parquet')
