"""Gap 4: choosing the minute to open/close the hedged funding pair (coin bought, contract sold), and trading bursts of the premium. 12 large coins, real coin and contract minutes. usage: pair.py FROM TO"""
import sys;from eng import *;from spot import C,W
fu=pd.read_parquet('/home/user/w/data/r2/intraday/fund/funding.parquet')
def series(c,a,b):
    o=[];P=[];S=[];t0=None
    for m in pd.period_range(a,b,freq='M').astype(str):
        J=json.load(open(D+m+'.json'));n=J['syms'];A=np.load(D+m+'.npy',mmap_mode='r');T=A.shape[1];s=c+'USDT';f=W+f'{s}_{m}.npy'
        t0=t0 or J['t0'];P.append(np.asarray(A[n.index(s)][:,[0,3]]) if s in n else np.full((T,2),np.nan));S.append(np.load(f)[:,:2] if os.path.exists(f) else np.full((T,2),np.nan))
    P=np.concatenate(P).astype('f8');S=np.concatenate(S).astype('f8');return t0,P[:,0]/S[:,0]-1,P[:,1]/S[:,1]-1
def cumfund(c,t0,T):
    f=fu[fu.sym==c+'USDT'];v=np.zeros(T+1);i=((f.ms.values-t0)//60000).astype(int);k=(i>=0)&(i<T);np.add.at(v,i[k]+1,f.rate.values[k]);return np.cumsum(v)[:T]   # paid to the holder of the pair (short contract)
def main(a,b):
    R=[];E=[];rng=np.random.default_rng(2)
    for c in C:
        t0,ex,pr=series(c,a,b);T=len(ex);F=cumfund(c,t0,T);exf=pd.Series(ex).ffill(limit=5).values
        for d in range(10080,T-1500,1440):
            w=pr[d-10080:d];w=w[np.isfinite(w)]
            if len(w)<5000 or not np.isfinite(exf[d+1]): continue
            day=pr[d:d+1440]
            for q in(.8,.9,.95,.99):
                hi,lo=np.quantile(w,q),np.quantile(w,1-q)
                for side,hit in(('open',day>=hi),('close',day<=lo)):
                    j=int(np.argmax(hit)) if hit.any() else 1440
                    for dl in(1,2):
                        z=d+j+dl;g=(exf[z]-exf[d+dl]) if side=='open' else (exf[d+dl]-exf[z]);fd=(F[z]-F[d+dl])*(-1 if side=='open' else 1)
                        R.append((c,d,side,q,dl,hit.any(),j,1e4*g,1e4*fd))
        # bursts
        n0=pd.Series(pr[::5]).rolling(288,min_periods=100).median().shift(1).values;norm=np.repeat(n0,5)[:T]
        for x in(.003,.005,.01,.02):
            for side in(1,-1):   # 1: premium far above: open extra pair, close at normal; -1: far below: holder leaves, comes back at normal
                t=1440;dv=side*(pr-norm)
                H=np.flatnonzero(dv>x)
                while True:
                    k=np.searchsorted(H,t)
                    if k>=len(H) or H[k]+2900>=T: break
                    t=H[k];w=dv[t+1:t+2881];w2=np.flatnonzero(w<.1*x);u=t+1+(w2[0] if len(w2) else 2879)
                    gg=side*(exf[t+1]-exf[u+1])+side*(F[u+1]-F[t+1]);E.append((c,t//1440,side,x,u-t,1e4*gg));t=u+1
    r=pd.DataFrame(R,columns='c d side q delay hit wait gap fund'.split()).dropna();r['tot']=r.gap+r.fund;e=pd.DataFrame(E,columns='c d side x mins gross'.split()).dropna();lab=a+'_'+b
    def by(g,k): z=g.groupby('d')[k].mean();return z.mean(),z.std()/len(z)**.5
    O=[]
    for (s,q,dl),g in r.groupby(['side','q','delay']): O.append(dict(side=s,q=q,delay=dl,n=len(g),hit=g.hit.mean(),wait_h=g.wait.mean()/60,gap=by(g,'gap')[0],fund=by(g,'fund')[0],tot=by(g,'tot')[0],se=by(g,'tot')[1],btc_eth=g[g.c.isin(['BTC','ETH'])].tot.mean()))
    O=pd.DataFrame(O);print(lab,'gain in bp of one leg pair, against acting at midnight');print(O.round(2).to_string(index=False));O.to_csv(OUT+f'pair_timing_{lab}.csv',index=False,float_format='%.3f')
    Q=[]
    for (s,x),g in e.groupby(['side','x']): m,se=by(g,'gross');Q.append(dict(side=s,x=x,n=len(g),days=g.d.nunique(),gross=m,net34=m-34,se=se,fill_mean=g.gross.mean(),med_min=g.mins.median(),coins=g.c.nunique(),per_coin_year=len(g)/12/(r.d.max()-r.d.min())*365*1440,pts=(g.gross-34).sum()/12/(r.d.max()-r.d.min())*365*1440/100))
    Q=pd.DataFrame(Q);print(Q.round(2).to_string(index=False));Q.to_csv(OUT+f'pair_bursts_{lab}.csv',index=False,float_format='%.3f')
if __name__=='__main__': main(*sys.argv[1:3])
