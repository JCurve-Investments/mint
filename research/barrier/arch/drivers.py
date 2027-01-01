"""adds own / driven part and breadth to every market. Saves /tmp/arch2.pkl"""
from des import *; import glob
P,K,S,C,M,F=pickle.load(open('/tmp/arch.pkl','rb'))
FX={}
for f in glob.glob('/tmp/core/income/fred_DEX*.csv'):
    c=f[-8:-4] if 0 else f.split('fred_DEX')[1][:-4]; s=pd.to_numeric(pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna(); FX[c]=(1/s if c in('USAL','USEU','USNZ','USUK') else s)[:'2025-06-30']      # foreign money per dollar
USE=['CAUS','JPUS','KOUS','MXUS','NOUS','SDUS','SFUS','SZUS','USAL','USEU','USNZ','USUK']; FX=pd.DataFrame({c:FX[c] for c in USE})
COM=['CL=F','CT=F','GF=F','HE=F','HG=F','HO=F','KC=F','LE=F','NG=F','OJ=F','PA=F','PL=F','RB=F','SB=F','SI=F','ZC=F','ZL=F','ZM=F','ZO=F','ZS=F','ZW=F']
def breadth(p,n=20):
    """share of 12 currencies in which the price is also at an n-day high; fx as of the noon before the close"""
    f=FX.reindex(p.index,method='ffill'); q=f.mul(p,axis=0); return (q>=q.rolling(n).max()-1e-12).mean(axis=1).where(f.notna().all(axis=1))
def add(D,ppy,brd):
    r=np.log(D.p).diff(); f=F.reindex(D.index).fillna(0) if ppy==252 else F.cumsum().ffill().reindex(D.index,method='ffill').diff().fillna(0); d=dict(halflife=125*ppy/252,min_periods=60); X=np.c_[f.values]; n=len(D); A=np.zeros((3,3))+np.eye(3)*1e-6; b=np.zeros(3); lam=.5**(1/(125*ppy/252)); B=np.zeros((n,3)); rv=np.nan_to_num(r.values)
    for t in range(n):
        x=X[t]; A=lam*A+np.outer(x,x); b=lam*b+x*np.clip(rv[t],-.3,.3)
        if t>60: B[t]=np.linalg.solve(A+np.eye(3)*1e-3*np.trace(A)/3*np.array([1,1,1]),b)
    L=int(round(30*ppy/365)); drv=pd.Series((np.vstack([np.zeros((1,3)),B[:-1]])*X).sum(1),D.index); s=np.fmax(D.v.values,1e-5)*L**.5; o=r.fillna(0)-drv
    D['own']=np.clip(o.rolling(L).sum().fillna(0).values/s,-2.5,2.5); D['drv']=np.clip(drv.rolling(L).sum().fillna(0).values/s,-2.5,2.5); D['brd']=0.
    if brd: z=breadth(D.p); g=(z.rolling(L,min_periods=1).max()-.5).fillna(0); D['brd']=g.values*(D.h0>.01).values
    return D
if __name__=='__main__':
    for m in P: add(P[m],252,m in COM)
    for m in C: add(C[m],365,False)
    add(M['btc'],365,False); add(M['gold'],252,True); pickle.dump((P,K,S,C,M,F),open('/tmp/arch2.pkl','wb')); print(P['GE'][['own','drv','brd']].describe().round(2)); print(P['CL=F'][['own','drv','brd']].describe().round(2))
