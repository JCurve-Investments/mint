"""Independent R3 engine. usage: engine.py theirs|all OUT.parquet
Finds the first strict fill of a resting 2 cent bid a contract and side, with context. No outcome is read here."""
import pandas as pd,numpy as np,glob,os,sys,datetime as dt
TH='/home/user/w/data/r2/predmarkets/trades/'; MY='/home/user/w/data/r2/review_r3/trades/'
def names(which,a='2024-07-01',b='2025-07-01'):
    L=[(os.path.basename(f)[:10],f,'old') for f in glob.glob(TH+'*.parquet')]
    if which=='all': L+=[(os.path.basename(f)[:10],f,'fresh') for f in glob.glob(MY+'*.parquet')]
    return sorted(x for x in L if x[0]<b)
def load(f,src):
    t=pd.read_parquet(f)
    if src=='old': t=t.rename(columns={'p':'yes'})
    t=t[t.ts<pd.Timestamp('2025-07-01',tz='UTC')]
    return t[['ticker','ts','yes','n','side','block']]
def scan(files,cut=99.,start='2021-01-01'):
    first={}; lastp={}; taken=set(); early=set(); out=[]; opened=[]
    for d,f,src in files:
        t=load(f,src); t=t.assign(ticker=t.ticker.astype(str),k=np.arange(len(t))).sort_values(['ticker','ts','k'],kind='stable')
        tk=t.ticker.values; ts=t.ts.dt.tz_localize(None).values.astype('datetime64[us]').astype('int64'); y=t.yes.values; n=t.n.values; isyes=(t.side.astype(str)=='yes').values; bl=t.block.values.astype(bool)
        if len(t)==0: continue
        b=np.r_[0,np.flatnonzero(tk[1:]!=tk[:-1])+1,len(t)]
        for i in range(len(b)-1):
            s,e=b[i],b[i+1]; name=tk[s]
            if name not in first: first[name]=int(ts[s]); opened.append((name,ts[s]))
            f0=first[name]; T=ts[s:e]; Y=y[s:e]; N=n[s:e]; U=isyes[s:e]; Z=bl[s:e]
            for buyyes in(True,False):       # taker buys YES at 99+ -> our NO bid; taker buys NO at 99+ -> our YES bid
                if (name,buyyes) in taken: continue
                if f0+60_000_000>T[0] and ((U==buyyes)&((Y if buyyes else 100-Y)>=cut-1e-6)&(T<f0+60_000_000)).any(): early.add((name,buyyes))
                q=(U==buyyes)&((Y if buyyes else 100-Y)>=cut-1e-6)&(T>=f0+60_000_000)
                if not q.any(): continue
                j=int(np.argmax(q)); taken.add((name,buyyes)); t0=T[j]
                P=Y if buyyes else 100-Y        # price of the side the taker bought
                m=t0//60_000_000; mm=(T//60_000_000==m)&q; inst=(T==t0)&(U==buyyes)
                pre=np.flatnonzero(T<t0); lp=P[pre[-1]] if len(pre) else lastp.get(name,(np.nan,0))[0]; 
                if len(pre)==0 and name in lastp: lp=lp if buyyes else 100-lp
                lt=T[pre[-1]] if len(pre) else lastp.get(name,(0,0))[1]
                pm=np.flatnonzero(T<=t0-60_000_000); fp=P[pm[-1]] if len(pm) else lp  # last price a minute before
                aft=np.flatnonzero(T>=t0+60_000_000); np1=P[aft[0]] if len(aft) else np.nan
                a5=np.flatnonzero(T>t0); nx=P[a5[0]] if len(a5) else np.nan
                out.append((name,not buyyes,src,d,t0,f0,float(N[mm].sum()),float(P[j]),lp,(t0-lt)/6e7 if lt else np.nan,fp,nx,np1,float(N[inst].sum()),float(P[inst].min()),int(inst.sum()),float(N[inst&(abs(P-98)<1e-6)].sum()),float(N[inst&(P>=cut-1e-6)].sum()),bool(Z[mm].any()),float(N[mm&Z].sum()),bool(((T==t0)&(U!=buyyes)).any()),(name,buyyes) in early))
            lastp[name]=(float(Y[-1]),int(T[-1]))
    c='ticker our_yes src file t0 first min_n px last gap_min last1m next next1m inst_n inst_lo inst_k at98 at99 block block_n mixed early'.split()
    return pd.DataFrame(out,columns=c),pd.DataFrame(opened,columns=['ticker','first'])
if __name__=='__main__':
    r,o=scan(names(sys.argv[1])); r['t0']=pd.to_datetime(r.t0,unit='us',utc=True); r['first']=pd.to_datetime(r['first'],unit='us',utc=True)
    r.to_parquet(sys.argv[2]); o.to_parquet(sys.argv[2].replace('.parquet','_open.parquet')); print(len(r),r.groupby('src').size().to_dict())
