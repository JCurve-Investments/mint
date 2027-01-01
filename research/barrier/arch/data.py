"""Panel, facts, specialists. Saves /tmp/arch.pkl. Nothing from July 2025 on."""
import sys; sys.dont_write_bytecode=True
H='/home/user/mint/research/'; sys.path[:0]=[H+'six/learner']
import shares as SH; from shares import *       # bookf, sw, roll, raw, soft5, L5, END
import glob
TB=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100
SC=.10/.18*.30                                 # panel unit: planned swing so that E1 is near 10%; later rescaled exactly
def hi(p,n): return pd.Series(p).rolling(n,min_periods=min(n,60)).max().values
def facts(p,v,ppy):
    k=ppy/365; c=lambda LL:np.clip(np.mean([raw(p,np.fmax(v,1e-5),max(2,int(round(L*k)))) for L in LL],0),-2,2)
    med=pd.Series(v).expanding(60).median().values
    return np.nan_to_num(np.c_[c((5,10)),c(L5),c((100,150,200)),c((365,)),np.clip(np.log(np.fmax(v,1e-5)/np.fmax(med,1e-5)),-1.5,1.5),np.clip((p/hi(p,int(365*k))-1)/(np.fmax(v,1e-5)*ppy**.5),-2,0)])
def books(p,v,tgv,ppy):
    """holdings 0..1 (share of full size) of E1's rule at several speeds, breakout, hold"""
    k=ppy/365; vy=v*ppy**.5; w0=np.minimum(tgv/np.maximum(vy,1e-4),1.); ma=roll(p,int(200*k)); o=np.ones(len(p)); fl=np.zeros(len(p))
    E=lambda LL:np.mean([bookf(p,soft5(raw(p,v,max(2,int(round(L*k))))),w0,ma,o,.15,1.,ppy,.2) for L in LL],0)
    d=np.mean([bookf(p,S0.donch(p,int(a*k),int(b*k)),w0,ma,o,9.,0.,ppy,.2) for a,b in((30,15),(80,40))],0)
    return w0,dict(E1=E(L5),fast=E((5,10)),slow=E(SL),brk=d,hold=bookf(p,o,w0,ma,o,9.,0.,ppy,.2))
def mk(p,idx,ir,ppy,kind,cost,tgv,idx_cut=252):
    v=np.nan_to_num(sw(p),nan=1.); w0,B=books(p,v,tgv,ppy); ex=np.r_[p[1:]/p[:-1]-1,0]-ir; s=SC/np.maximum(tgv,.01); u=np.clip(ex*s,-.35,.35)
    D=pd.DataFrame(dict(u=u,c=cost*s,w0=w0,**B),index=idx); X=facts(p,v,ppy)
    for i in range(6): D[f'x{i}']=X[:,i]
    D['v']=v; D['p']=p; D['xE']=D.E1*D.u-D.c*D.E1.diff().abs().fillna(0); D['h0']=D.E1; return D.iloc[idx_cut:-1],kind
def main():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj','kind']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[y.date<END]; y['p']=y.adj.where(y.adj>0,y.c); P={}; K={}
    DRV={m:y[y.m==m].set_index('date').c for m in('DX-Y.NYB','^IRX','^GSPC')}
    for m,g in y[~y.m.isin(['^VIX','^IRX','GC=F','GLD'])].groupby('m'):
        s=g.set_index('date').p.dropna(); s=s[~s.index.duplicated()]; s=s[s>0]
        if len(s)<1512: continue
        p=s.values.astype(float); t=TB.reindex(s.index,method='ffill').fillna(.03).values; dt=np.r_[np.diff(s.index.values).astype('timedelta64[D]').astype(float),1]
        v=np.nan_to_num(sw(p),nan=1.); tg=.7*pd.Series(v*252**.5).expanding(60).median().fillna(9.).values
        kd='share' if g.kind.iloc[0]=='share' else 'fut' if m.endswith(('=F','=X')) or m=='DX-Y.NYB' else 'fund'
        P[m],K[m]=mk(p,s.index,t/365*dt,252.,kd,.0005,tg)
    S={}
    for kd in('share','fund','fut'):
        for i,m in enumerate(sorted(x for x in K if K[x]==kd)): S[m]='ABACABACAB'[i%10]      # 5:3:2
    C={}; c=pd.read_parquet('/tmp/core/income/coins.parquet',columns=['s','date','c']); c=c[c.date<END]
    for m,g in c.groupby('s'):
        if m=='BTCUSDT' or any(z in m for z in('UPUSDT','DOWNUSDT','TUSD','USDC','USDP','FDUSD','BUSD','PAXG','EUR','GBP','DAI','AEUR','USDE','USTC','WBTC')): continue
        s=g.set_index('date').c; s=s[~s.index.duplicated()].asfreq('D').ffill(); s=s[s>0]
        if len(s)<500: continue
        p=s.values.astype(float)
        if np.abs(p[1:]/p[:-1]-1).max()>4: continue
        v=np.nan_to_num(sw(p),nan=1.); tg=.7*pd.Series(v*365**.5).expanding(60).median().fillna(9.).values
        C[m],_=mk(p,s.index,TB.reindex(s.index,method='ffill').values/365,365.,'coin',.0010,tg,200)
    M={}
    for a,f,tgt,ppy,cost in(('btc','btc',.40,365.,.0010),('gold','gold',.12,252.,.0005)):
        b=pd.read_csv(H+f'bottle2/base_{f}.csv',index_col=0,parse_dates=True); 
        # longer price record for the facts only
        if a=='btc': W=RL.btc(); k=4
        else: W=RL.gld(); k=1
        q=W['p'][::k]; d=pd.DatetimeIndex(W['days']); n=min(len(q),len(d)); q=q[:n].astype(float); d=d[:n]
        D,_=mk(q,d,np.r_[W['ir'],W['ir'][-1:]][:n]/ppy,ppy,a,cost,np.full(n,tgt),0); D=D.reindex(b.index); s=SC/tgt
        D['held']=b.held; D['tb']=b.tb; D['xE']=(b.e1-b.tb)*s; D['E1']=b.held; D['h0']=b.held.shift(1) if a=='btc' else b.held; D=D.dropna(subset=['u','h0']); D['k']=1/s; M[a]=D
    F=pd.DataFrame({'dxy':np.log(DRV['DX-Y.NYB']).diff(),'irx':DRV['^IRX'].diff().clip(-.5,.5),'spx':np.log(DRV['^GSPC']).diff()}); pickle.dump((P,K,S,C,M,F),open('/tmp/arch.pkl','wb'))
    print({k:(sum(K[m]==k and S[m]==s for m in K)) for k in('share','fund','fut') for s in 'A'},pd.Series([K[m]+S[m] for m in K]).value_counts().to_dict(),'coins',len(C)); D=M['btc']; print(D[['u','xE','E1','w0','h0']].describe().round(4)); z=(D.E1*D.u-D.c*D.E1.diff().abs()).dropna(); print('btc rebuilt by day average vs true',np.corrcoef(z,D.xE.loc[z.index])[0,1],z.mean()/D.xE.mean())
    D=M['gold']; z=(D.E1*D.u-D.c*D.E1.diff().abs()).dropna(); print('gold',np.corrcoef(z,D.xE.loc[z.index])[0,1],z.mean()/D.xE.mean())
if __name__=='__main__': main()
