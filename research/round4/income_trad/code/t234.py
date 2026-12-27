from common import *
import openpyxl
def xl(f):
    ws=openpyxl.load_workbook(D+f+'.xlsx',read_only=True,data_only=True).worksheets[0]
    R_=[r for r in ws.iter_rows(values_only=True)]; return R_
def dt(v):
    try: return pd.to_datetime(v,format='%m/%d/%Y') if isinstance(v,str) else pd.Timestamp(v) if v is not None and not isinstance(v,(int,float)) else pd.NaT
    except Exception: return pd.NaT
def table(f,hkey):
    R_=xl(f); k=[i for i,r in enumerate(R_) if hkey(r)][0]; h=R_[k]; rows=[(dt(r[0]),)+tuple(r[1:]) for r in R_[k+1:] if r and r[0] is not None and dt(r[0]) is not pd.NaT]
    d=pd.DataFrame(rows).set_index(0); d.columns=[str(x) for x in h[1:]]; d=d.loc[:,[c!='None' for c in d.columns]].apply(pd.to_numeric,errors='coerce'); d.index=d.index+pd.offsets.MonthEnd(0); return cut(d[d.index.notna()])
def scale(x,w=36,tgt=.10,lagfloor=.4):
    s=x.rolling(w,min_periods=24).std().shift(1)*np.sqrt(12); s=s.clip(lower=lagfloor*s.expanding().median()); return (x/s*tgt).dropna()
def spx_m():
    p=px('^GSPC').adj.resample('ME').last().pct_change(); rf=fred('DTB3').resample('ME').mean().shift(1)/1200; d=px('SPY').adj.resample('ME').last().pct_change(); return (p+.02/12).combine_first(p).where(d.isna(),d)-rf
def roll_alpha(x,m,w=36):
    "remove shares with betas from past months only"
    z=pd.DataFrame({'x':x,'m0':m,'m1':m.shift(1)}).dropna(); o=pd.Series(np.nan,z.index); 
    for i in range(24,len(z)):
        w_=z.iloc[max(0,i-w):i].values; b=betas(w_); o.iloc[i]=z.x.iloc[i]-z.m0.iloc[i]*b[1]-z.m1.iloc[i]*b[2]
    return o.dropna()
def rep(x,m=None,cost=0.):
    y=x-cost/1200; o=dict(start=str(y.index[0].date()),end=str(y.index[-1].date()),mean=y.mean()*1200,sd=y.std()*np.sqrt(12)*100,sr=sr(y,12),se=blockse(lambda q:sr(q,12),y.values,3),worst_month=y.min()*100,dd=dd(y))
    if m is not None:
        z=pd.DataFrame({'x':y,'a':m,'b':m.shift(1)}).dropna(); 
        if len(z)>24: b=betas(z.values); o.update(beta=b[1]+b[2],resid_sr=resid_sr(z.values,12),resid_se=blockse(lambda q:resid_sr(q,12),z.values,3))
    return {k:(float(v) if not isinstance(v,str) else v) for k,v in o.items()}
def load():
    C_=table('Century-of-Factor-Premia-Monthly',lambda r:r and r[0]=='Date'); 
    T=table('Time-Series-Momentum-Factors-Monthly',lambda r:r and 'TSMOM^CM' in [str(x) for x in r]); 
    p=pd.read_csv(D+'pp/index_return.csv').pivot(index='date',columns='id',values='mtd'); p.index=pd.to_datetime(p.index)+pd.offsets.MonthEnd(0); return C_,T,cut(p)
if __name__=='__main__':
    CC,T,P=load(); m=spx_m(); rf=fred('DTB3').resample('ME').mean().shift(1)/1200; res={}
    print(CC.shape,CC.index[0],CC.index[-1],T.shape,T.columns.tolist(),T.index[0],T.index[-1],P.shape,P.index[-1])
    mm=CC['Equity indices Market']; m=m.combine_first(mm*1.0)
    S={}
    x=scale(CC['All Macro Multi-style'].dropna()); S['T2']=x
    for l,a,b in(('MAIN 2013-2025','2013',None),('1926-2012',None,'2012'),('1926-1971',None,'1971'),('1972-2012','1972','2012'),('2013-2018','2013','2018'),('2019-2025','2019',None)): res['T2 '+l]=rep(x[a:b],m,2.); 
    res['T2 no cost 2013-']=rep(x['2013':],m,0.)
    for c in ('All Macro Value','All Macro Momentum','All Macro Carry','All Macro Defensive','Equity indices Multi-style','Fixed income Multi-style','Currencies Multi-style','Commodities Multi-style','All Stock Selection Multi-style','All asset classes Multi-style'):
        y=scale(CC[c].dropna()); res['T2 part '+c]={'to2012':rep(y[:'2012'],None,2.)['sr'],'2013on':rep(y['2013':],None,2.)['sr'],'se':rep(y['2013':],None,2.)['se']}
        if c.startswith('All asset'): S['T2 with shares']=y
    t=[c for c in T.columns if c=='TSMOM'][0]; x=scale(T[t].dropna()); S['T3']=x
    for l,a,b in(('MAIN 2012-2025','2012',None),('to 2011',None,'2011'),('2012-2018','2012','2018'),('2019-2025','2019',None)): res['T3 '+l]=rep(x[a:b],m,2.)
    ids=['iRVI','iQNT','iGBM','iMFT','iMST']; E=P.sub(rf.reindex(P.index),axis=0); A={}
    for c in E: 
        a=roll_alpha(E[c].dropna(),m); A[c]=scale(a); y=A[c]['2005':]; res['T4 '+c]={'raw sr':sr(E[c].dropna(),12),'share-free sr after 2 pts':rep(y,None,2.)['sr'],'since2013':rep(y['2013':],None,2.)['sr'],'se':rep(y,None,2.)['se'],'first-order autocorr':float(E[c].autocorr()),'swing %':float(E[c].std()*np.sqrt(12)*100),'link T3':float(A[c].corr(S['T3']))}
    b=pd.DataFrame({k:A[k] for k in ids}).dropna(thresh=4).mean(axis=1); b=scale(b); S['T4']=b
    for l,a,bb in(('MAIN','2003',None),('to 2012',None,'2012'),('2013-2025','2013',None)): res['T4 '+l]=rep(b[a:bb],m,2.)
    mf=scale(E['iMFT'].dropna()); S['MFT']=mf; res['Real trend funds after fees 2012-']=rep(mf['2012':],m,0.); res['same to 2011']=rep(mf[:'2011'],m,0.); res['link AQR trend with real trend funds since 2002']=float(mf.corr(S['T3']))
    ev={}
    for nm,a,bb in(('1987 Oct','1987-10','1987-10'),('1998 Aug-Oct','1998-08','1998-10'),('2007 Aug','2007-08','2007-08'),('2008','2008-01','2008-12'),('2018 Feb','2018-02','2018-02'),('2020 Feb-Mar','2020-02','2020-03'),('2022','2022-01','2022-12')):
        ev[nm]={k:(round(float(v[a:bb].sum()*100),1) if len(v[a:bb]) else None) for k,v in S.items()}; ev[nm]['shares']=round(float(m[a:bb].sum()*100),1)
    res['events, % at 10% swing before cost']=ev
    pd.DataFrame(S).to_csv(OUT+'monthly_streams.csv'); m.to_csv(OUT+'spx_m.csv')
    from scipy.stats import norm
    t1=json.load(open(OUT+'t1.json'))['POOL (main, unused markets)']; pv={'T1':(t1['resid_sr'],t1['se']),**{k:(res[k+q]['sr'],res[k+q]['se']) for k,q in(('T2',' MAIN 2013-2025'),('T3',' MAIN 2012-2025'),('T4',' MAIN'))}}
    pp={k:float(1-norm.cdf(a/b)) for k,(a,b) in pv.items()}; o=sorted(pp,key=pp.get); h=0; H={}
    for i,k in enumerate(o): h=max(h,min(1,pp[k]*(4-i))); H[k]=h
    res['tests']={k:dict(est=pv[k][0],se=pv[k][1],p=pp[k],holm=H[k]) for k in pv}
    json.dump(res,open(OUT+'t234.json','w'),indent=1)
    for k,v in res.items(): print(k,{a:(round(b,2) if isinstance(b,float) else b) for a,b in v.items()} if isinstance(v,dict) else v)
