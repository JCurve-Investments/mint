"""Own rebuild of OPTQ, written before run.py was read. A strip, B condor, tradeable vol, index contract."""
import warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,sys,os
from scipy.special import ndtr as N
from scipy.optimize import brentq
IDX=dict(spy='VIX',qqq='VXN',iwm='RVX')
def bs(F,K,v,T,c):  # undiscounted
    s=np.maximum(v*np.sqrt(T),1e-6); d=np.log(F/K)/s+s/2; x=F*N(d)-K*N(d-s); return np.where(c,x,x-F+K)
def dl(F,K,v,T,c):
    s=np.maximum(v*np.sqrt(T),1e-6); d=np.log(F/K)/s+s/2; return N(d)-np.where(c,0,1)
def iv(p,F,K,T,c):
    try: return brentq(lambda v:float(bs(F,K,v,T,c))-p,.01,3)
    except Exception: return np.nan
tb=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(tb,errors='coerce').dropna()/100
def run(t):
    u=pd.read_parquet(f'/tmp/opt/{t}.U.ok'); u=u.set_index(pd.to_datetime(u.date)).sort_index(); C=u.close.astype(float); 
    div=u.dividend_amount.astype(float).fillna(0)
    spl=u.split_coefficient.astype(float).fillna(1); ret=(C*spl+div)/C.shift(1)-1; 
    V=pd.read_csv(f'/tmp/opt/f/{IDX[t]}CLS.csv',index_col=0,parse_dates=True).iloc[:,0]; V=pd.to_numeric(V,errors='coerce').reindex(C.index).ffill(limit=3)/100
    lr=np.log1p(ret); cl=lr.fillna(0).cumsum(); P=np.exp(cl); sd=lr.rolling(60).std(); side=(cl-cl.shift(60)).abs()<.5*sd*60**.5; off=P.rolling(50).mean()<P.rolling(200).mean(); gate=(side|off).shift(1).fillna(False).astype(bool)
    ix=C.index; pos={d:i for i,d in enumerate(ix)}; cv=C.values; rr=tb.reindex(ix).ffill().fillna(.014).values; rv=ret.values+(.0125/252 if t=='iwm' else 0); out=[]; void={}
    for y in range(2008,2026):
        if not os.path.exists(f'/tmp/opt/{t}.{y}.ok'): continue
        D=pd.read_parquet(f'/tmp/opt/{t}.{y}.ok')
        for day,g in D.groupby('date'):
            if day not in pos: void['noday']=void.get('noday',0)+1; continue
            i=pos[day]; n=(g.expiration-day).dt.days; e=g.expiration[(n-30).abs().idxmin()]; g=g[g.expiration==e]; nd=(e-day).days
            j=ix.searchsorted(e,side='right')-1
            if e>ix[-1]: void['end']=void.get('end',0)+1; continue
            T=nd/365; S=cv[i]; r=rr[i]; g=g[(g.ask>0)&(g.ask>=g.bid)]; 
            c=g[g.type=='call'].drop_duplicates('strike').set_index('strike').sort_index(); p=g[g.type=='put'].drop_duplicates('strike').set_index('strike').sort_index()
            k=c.index.intersection(p.index); k=k[(k>.9*S)&(k<1.1*S)]
            if len(k)<5: void['few']=void.get('few',0)+1; continue
            mc=(c.bid+c.ask)/2; mp=(p.bid+p.ask)/2; z=(mc[k]-mp[k]); k0=z.abs().idxmin(); df=np.exp(-r*T); F=k0+z[k0]/df
            if abs(F/S-1)>.02: void['par']=void.get('par',0)+1; continue
            va=np.nanmean([iv(mc[k0]/df,F,k0,T,1),iv(mp[k0]/df,F,k0,T,0)]); w=va*T**.5
            if not w>0: void['iv']=void.get('iv',0)+1; continue
            o=dict(d=day,F=F,S=S,va=va,nd=nd,V=V.iloc[i],gate=gate.iloc[i],mkt=t,spr=100*(c.ask[k0]-c.bid[k0])/S)
            # strip
            def leg(q,cp):
                sg=1 if cp else -1; lo,hi=(F,F*np.exp(2*w)) if cp else (F*np.exp(-2*w),F); q=q[q.ask>0]; s=q[(q.index>=lo)&(q.index<=hi)&(q.bid>0)]
                KK=q.index.values.astype(float); kw=KK[np.abs(np.log(KK/F)-sg*2*w).argmin()]; s=s[s.index!=kw]
                if len(s)<3 or abs(np.log(kw/F))<1.5*w or abs(np.log(kw/F))>2.6*w: return None
                Ks=s.index.values.astype(float); dk=np.gradient(Ks); wt=dk/Ks**2
                return np.r_[Ks,kw],np.r_[wt,-wt.sum()],np.r_[s.bid.values,q.ask[kw]],np.r_[(s.bid+s.ask).values/2,(q.bid[kw]+q.ask[kw])/2],np.full(len(Ks)+1,cp)
            a,b=leg(c,1),leg(p,0)
            if a is None or b is None: void['strip']=void.get('strip',0)+1; continue
            K,W,Pb,Pm,cp=[np.r_[x,y_] for x,y_ in zip(a,b)]; rec=(W*Pb).sum()/df; recm=(W*Pm).sum()/df
            pay=lambda s:(W*np.where(cp,np.maximum(s-K,0),np.maximum(K-s,0))).sum()
            ends=F*np.exp(np.linspace(-4*w,4*w,81)); wp=max(pay(s) for s in np.r_[ends,K]); ml=wp-rec; mlm=wp-recm
            h=0.;hc=0.;prev=0.;sf=1.
            for m in range(i,j):
                tl=max((e-ix[m]).days,0.5)/365; sm=cv[m]*sf; f=sm*(F/S)**(tl/T); de=(W*dl(f,K,va,tl,cp)).sum() # book short: -de, hedge +de shares
                hc+=abs(de-prev)*sm*1e-4; prev=de; h+=de*sm*(rv[m+1]-rr[m]*(ix[m+1]-ix[m]).days/365)
            hc+=abs(prev)*cv[j]*1e-4; sT=cv[j]; L=pay(sT)
            # tradeable flat vol equal to book value
            g_=lambda v:(W*bs(F,K,v,T,cp)).sum()
            def eq(x):
                try: return brentq(lambda v:g_(v)-x,.02,2.)
                except Exception: return np.nan
            o.update(A=(rec-L+h-hc)/ml,Am=(recm-L+h-hc)/mlm,A0=(rec-L)/ml,Awrong=(rec-L-h-hc)/ml,vb=eq(rec),vm=eq(recm),
              ml=ml/(w*w/2), n=len(K), strd=((W[W>0]*Pm[W>0]).sum()*2/df/T)**.5, sgn=np.sign(sT/S-1))
            # condor
            def near(q,x): return q.index[np.abs(np.log(q.index.values.astype(float)/F)-x).argmin()]
            cs,cl_,ps,pl=near(c,w),near(c,2*w),near(p,-w),near(p,-2*w)
            if cl_>cs and pl<ps:
                cr=(c.bid[cs]-c.ask[cl_]+p.bid[ps]-p.ask[pl]-4*.0065)/df; crm=((mc[cs]-mc[cl_]+mp[ps]-mp[pl]))/df; wd=max(cl_-cs,ps-pl); x=min(max(sT-cs,0),cl_-cs)+min(max(ps-sT,0),ps-pl); o.update(B=(cr-x)/(wd-cr),Bm=(crm-x)/(wd-crm),wonB=cr>x)
            # index contract, 21 sessions and same window
            for nm,KV in (('D0',V.iloc[i]),('D1',V.iloc[i]-.01),('Dvb',o['vb']),('Dvm',o['vm'])):
                for win,z in (('',i+21),('w',j)):
                    if z<len(ix) and KV>0: R=(lr.values[i+1:z+1]**2).mean()*252; o[nm+win]=max((KV*KV-R)/(2*KV),-1.5*KV)/(1.5*KV)
            o['rv']=((lr.values[i+1:j+1]**2).mean()*252)**.5; out.append(o)
    print(t,len(out),void,flush=True); return pd.DataFrame(out)
if __name__=='__main__':
    t=sys.argv[1]; run(t).to_pickle(f'/tmp/rev_{t}.pkl')
