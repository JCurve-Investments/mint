from t234 import *
DROP={'BMNIX','PMOTX','MSTVX'}  # wrong product or launched after the shelf years; decided on names only
L=[x for x in open(os.path.dirname(os.path.abspath(__file__))+'/fundlist.txt').read().split() if x not in DROP]
rf=fred('DTB3').resample('ME').mean().shift(1)/1200; m=pd.read_csv(OUT+'spx_m.csv',index_col=0,parse_dates=True).iloc[:,0]
F={}
for t in L:
    f=D+f'funds/{t}.json'
    if not os.path.exists(f): continue
    j=json.load(open(f))['chart']['result'][0]
    if not j.get('timestamp'): continue
    i=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
    a=pd.Series(np.array(j['indicators']['adjclose'][0]['adjclose'],float),i).dropna(); a=cut(a[~a.index.duplicated()]); r=a.pct_change(); bad=r.abs()>.15
    if bad.any(): print('jumps',t,r[bad].round(3).to_dict())
    F[t]=a.resample('ME').last().pct_change(fill_method=None).iloc[2:]-rf
X=pd.DataFrame(F).dropna(how='all'); dead=1-X.shape[1]/len(L); print('names',len(L),'with prices',X.shape[1],'missing share',round(dead,2))
def run(X,pick,w=36,start='2010-01'):
    ix=X.index; W=pd.DataFrame(0.,ix,X.columns); H=pd.DataFrame(np.nan,ix,X.columns); keep=None; n=[]
    for t in range(w+1,len(ix)):
        P=X.iloc[t-w:t]; ok=[c for c in X if P[c].notna().all() and np.isfinite(X[c].iloc[t])]
        Z=np.c_[np.ones(w),m.reindex(ix).values[t-w:t],m.reindex(ix).shift(1).values[t-w:t]]
        if len(ok)<3 or not np.isfinite(Z).all(): continue
        Y=P[ok].values; b=np.linalg.lstsq(Z,Y,rcond=None)[0]; e=Y-Z[:,1:]@b[1:]; s=e.std(0); sh=pd.Series(e.mean(0)/s,ok)
        if pick and (ix[t].month==1 or keep is None): keep=set(sh.nlargest(max(1,int(round(len(ok)/3)))).index)
        use=[c for c in ok if not pick or c in keep]; 
        if not use: use=ok
        iv=pd.Series(1/np.maximum(s,.005),ok)[use]; W.loc[ix[t],use]=(iv/iv.sum()).values
        mm=m.reindex(ix).values; H.loc[ix[t],ok]=X[ok].iloc[t].values-mm[t]*b[1]-mm[t-1]*b[2]; n.append(len(use))
    f=W.sum(axis=1)>0; g=(W*H.fillna(0)).sum(axis=1)[f]; raw=(W*X.fillna(0)).sum(axis=1)[f]; return g[start:],raw[start:],W[f][start:],n
res={}
if __name__=='__main__':
    A={}
    for k,p in(('T5a all',False),('T5b best third',True)):
        g,raw,W,n=run(X,p); A[k]=g; A[k+' raw']=raw
        for lab,a in(('',None),(' since 2015','2015'),(' since 2020','2020')):
            for q,pen in(('',0),(' dead charged',dead*1.5)): res[k+lab+q]=rep(g[a:],None,0); res[k+lab+q]=rep(g[a:]-pen/1200,None,0)
            res[k+lab+' shares left in']=rep(raw[a:],m)
        res[k+' last weights']={c:round(float(v),2) for c,v in W.iloc[-1].nlargest(12).items()}; res[k+' funds']=[min(n),max(n)]
    for lab,a,b in(('2018 Feb','2018-02','2018-02'),('2020 Feb-Mar','2020-02','2020-03'),('2022','2022-01','2022-12')): res['raw % '+lab]={k:float(v[a:b].sum()*100) for k,v in A.items()}
    # own-minus-QMNIX sensitivity: which fund makes it
    g2,_,_,_=run(X.drop(columns=['QMNIX','QSPIX']),False); res['T5a without the two AQR style funds']=rep(g2)
    g3,_,_,_=run(X.drop(columns=['QMNIX','QSPIX']),True); res['T5b without the two AQR style funds']=rep(g3)
    # skill-free picks for T5b: 200 random thirds each January
    rg=np.random.default_rng(3); H=None
    ga,ra,Wa,_=run(X,False); 
    pd.DataFrame(A).to_csv(OUT+'t5_monthly.csv')
    from scipy.stats import norm
    j=json.load(open(OUT+'t234.json')); pv={k:v['p'] for k,v in j['tests'].items()}
    for k,q in(('T5a','T5a all dead charged'),('T5b','T5b best third dead charged')): pv[k]=float(1-norm.cdf(res[q]['sr']/res[q]['se']))
    o=sorted(pv,key=pv.get); h=0; Ho={}
    for i,k in enumerate(o): h=max(h,min(1,pv[k]*(6-i))); Ho[k]=h
    res['holm of 6']=Ho; res['p']=pv; res['missing share']=dead
    json.dump(res,open(OUT+'t5.json','w'),indent=1,default=float)
    for k,v in res.items(): print(k,{a:(round(b,3) if isinstance(b,float) else b) for a,b in v.items()} if isinstance(v,dict) else v)
