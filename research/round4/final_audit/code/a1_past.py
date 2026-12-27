"""Blind rebuild of the past, from SPEC.md, SPEC_V2.md (A-C, G) and the written candidate definitions. Own code; final/code not opened.
Taken as recorded: crash-order daily income, CORE's fund reserve. Ledger: one pooled account, every 6 hours; exchanges/keepers are not split."""
import numpy as np, pandas as pd, json, sys
CUT=pd.Timestamp('2025-07-01'); R='/home/user/mint/research/'; O=R+'round4/final_audit/out/'
def cut(s): s=s[s.index<CUT]; assert s.index.max()<CUT; return s
h=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True); h=cut(h)
hc=h.close.copy(); hc.index=hc.index+pd.Timedelta(hours=1)           # stamped at the moment of the close
hc=hc[hc.index<=CUT]; hc=hc.resample('1h').last().ffill()
fd=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',index_col=0,parse_dates=True).last_funding_rate; fd=cut(fd)
tb=cut(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).DTB3).resample('1D').last().ffill()/100
g=cut(pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).close); g=g['2012':]
gp=g*np.exp(.004*(g.index-g.index[0]).days.values/365)                # fund fee put back
port=cut(pd.read_csv(R+'grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)); crash=port['crash orders cautious']; resv=port['fund reserve cautious']
L=.5**(1/20)
def vol(p):
    r=p[1:]/p[:-1]-1; v=np.full(len(p),np.nan); x=r[0]**2; v[1]=x
    for i in range(1,len(r)): x=L*x+(1-L)*r[i]**2; v[i+1]=x
    return np.sqrt(v)
def book(p,sig,tgt,ann,r200,lag=0,start=0):
    """p prices; returns size held after decision i (lag=1: decision of i-1 is filled at i)"""
    v=vol(p); n=len(p); held=np.zeros(n); s=0.; idx=hi=1.; under0=False; pend=0.
    m200=pd.Series(p).rolling(200).mean().values
    for i in range(1,n):
        idx*=1+s*(p[i]/p[i-1]-1); hi=max(hi,idx)
        if lag: s=pend
        if i<start or not v[i]>0: held[i]=s; pend=s; continue
        w=sig[i]*min(tgt/(v[i]*np.sqrt(ann)),1)
        if idx<.85*hi: w*=.5
        u=bool(r200 and m200[i]==m200[i] and p[i]<m200[i])
        if u: w*=.5
        w=min(w,.85); cur=s
        go=abs(w-cur)>.20 or (w==0 and cur>0) or (r200 and u!=under0 and sig[i]>0)
        under0=u
        new=w if go else cur
        if lag: pend=new
        else: s=new
        held[i]=s
    return held,v
def btc_books(r200):
    out={};vv={}
    for H in (0,6,12,18):
        p=hc[(hc.index.hour==H)&(hc.index>=pd.Timestamp('2015-07-21'))]; a=p.values
        sig=np.r_[np.zeros(30),(a[30:]>a[:-30])*1.]
        s,v=book(a,sig,.40,365,r200); out[H]=pd.Series(s,p.index); vv[H]=pd.Series(v,p.index)
    ix=pd.date_range('2015-07-21',CUT,freq='6h')
    W=pd.concat([out[k].reindex(ix).ffill() for k in out],axis=1).fillna(0).mean(axis=1)
    V=pd.concat([vv[k].reindex(ix).ffill() for k in vv],axis=1).mean(axis=1).fillna(.03)
    return W,V
def gold_book(p):
    c=p.resample('1D').last().ffill(); s=((c.rolling(50).mean()>c.rolling(200).mean())*1.).reindex(p.index).values
    w,v=book(p.values,s,.12,252,False,lag=1); return pd.Series(w,p.index),pd.Series(v,p.index)
Wm,Vb=btc_books(False); W2,_=btc_books(True); Wg,Vg=gold_book(gp)
ix=Wm.index; P=hc.reindex(ix).ffill()
# gold value known at 00:00 after its session
def at_midnight(s): t=s.copy(); t.index=t.index+pd.Timedelta(days=1); return t.reindex(ix[ix.hour==0]).ffill()
GP=at_midnight(gp); GW=at_midnight(Wg); GV=at_midnight(Vg); sess=set((gp.index+pd.Timedelta(days=1)))
TB=tb.reindex(pd.date_range(ix[0],ix[-1])).ffill()
F8=fd.resample('6h').sum()  # funding by 6 h
def refined(W,start,crashon=False,F=.03,coin=.375,gfee=.001):
    """one pooled account"""
    t0=pd.Timestamp(start); k=np.where(ix==t0)[0][0]; E=1.; S=coin*E; Q=Wm.iloc[k]*0+.5*W.iloc[k]*E-S; p0=P.iloc[k]; day=t0
    gv=.5*GW[t0]*E; gp0=GP[t0]; wl=W.iloc[k]; gwl=GW[t0]; rec={t0:1.}; cost=0
    for j in range(k+1,len(ix)):
        t=ix[j]; p=P.iloc[j]; r=p/p0-1; p0=p; tbr=TB[t.normalize()-pd.Timedelta(days=0 if t.hour else 1)]-.0025
        f=F/365/4 if F is not None else (F8.get(t-pd.Timedelta(hours=6),.0) if t>pd.Timestamp('2020-01-01') else .03/1460)
        bills=E-S-gv-(.1*E if crashon else 0)
        fundfrac=.135/.375
        E+=S*r+Q*r-Q*f+bills*tbr/1460-S*fundfrac*.0025/1460
        S*=1+r; Q*=1+r
        w=W.iloc[j]; v=Vb.iloc[j]; c=0
        if t.hour==0:
            d=t-pd.Timedelta(days=1)
            gr=GP[t]/gp0-1; gp0=GP[t]; E+=gv*(gr-gfee/365); gv*=1+gr
            if crashon and d in crash.index: E+=crash[d]*E
            gt=.5*GW[t]*E
            if GW[t]!=gwl or (t in sess and abs(gv-gt)>.02*E): c+=.0005*abs(gt-gv); gv=gt; gwl=GW[t]
            if abs(S-coin*E)>.0375*E: # correction, funds first; contract the other way
                x=coin*E-S; c+=abs(x)*(.0005+.0005+.0002); S+=x; Q-=x
        X=.5*w*E
        if w!=wl or (t.hour==0 and abs(S+Q-X)>.02*E):
            x=X-S-Q; c+=abs(x)*(.0005+.0003+.02*v); Q+=x; wl=w
        E-=c; cost+=c/E
        if t.hour==0: rec[t]=E
    e=pd.Series(rec); out=e.pct_change().dropna(); out.index=out.index-pd.Timedelta(days=1); return out,cost
def original(W,start):
    """recorded MINT: SPEC section A, half/half, daily; gold = fund closes incl. its fee"""
    d=ix[ix.hour==0]; r6=P.pct_change().shift(-1); 
    b=(1+(W*r6)).groupby(ix.normalize()).prod()-1; wm=W.groupby(ix.normalize()).mean()
    tr=(W.diff().abs()*(.0008+.02*Vb)).groupby(ix.normalize()).sum()*1.0
    bh=b-tr-(wm-.75)*.03/365-.01/365
    gr=GP.pct_change().shift(-1).reindex(bh.index).fillna(0); gw=GW.reindex(bh.index); gc=gw.diff().abs()*(.0032+.02*GV.reindex(bh.index))
    gh=gw*(gr-.004/365)-gc+(1-gw)*(TB.reindex(bh.index)-.0025)/365
    # daily resets: net bitcoin and gold
    m=.5*bh+.5*gh
    nb=(.5*W.groupby(ix.normalize()).last()); re=(nb*(1+P.pct_change(4).reindex(bh.index).shift(-1))/(1+m)-nb).abs()*(.0008+.02*Vb.reindex(bh.index))
    rg=(.5*gw*(1+gr)/(1+m)-.5*gw).abs()*(.0032+.02*GV.reindex(bh.index))
    m=m-re-rg; return m[(m.index>=start)&(m.index<CUT)].dropna()
def fundtrend(start):
    """CORE's trend: 15:00 New York decides, 16:00 fills, New York sessions; coin funds .25%, gold funds .10%, 200-day rule"""
    n=hc.copy(); n.index=n.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); n=n[~n.index.duplicated()]
    p15=n[n.index.hour==15]; p16=n[n.index.hour==16]; p15.index=p15.index.normalize(); p16.index=p16.index.normalize()
    p15=p15['2015-07-21':]; ss=gp.index[(gp.index>=p15.index[0])]; p16=p16.reindex(ss); a=p15.values
    c30=p15.shift(30); m2=p15.rolling(200).mean(); v=pd.Series(vol(a),p15.index)
    gw=Wg.reindex(ss); T=TB.reindex(ss).ffill()
    E=1.;s=0.;B=0.;G=0.;idx=hi=1.;u0=False;rec={};px=p16.iloc[0];gx=gp[ss[0]];pd0=ss[0];gl=0
    for t in ss[1:]:
        r=p16[t]/px-1;gr=gp[t]/gx-1;dd=(t-pd0).days;px=p16[t];gx=gp[t];pd0=t
        E+=B*r+G*gr+(E-B-G)*(T[t]-.0025)*dd/365-B*.0025*dd/365-G*.001*dd/365; B*=1+r;G*=1+gr
        idx*=1+s*r;hi=max(hi,idx); x=p15[t]; sg=float(x>c30[t]) if c30[t]==c30[t] else 0.
        w=sg*min(.4/(v[t]*np.sqrt(365)),1)
        if idx<.85*hi:w*=.5
        u=bool(m2[t]==m2[t] and x<m2[t]); w*=.5 if u else 1; w=min(w,.85)
        ch=abs(w-s)>.2 or (w==0 and s>0) or (u!=u0 and sg>0); u0=u; c=0
        if ch: s=w
        if (ch or abs(B-.5*s*E)>.02*E): c+=abs(.5*s*E-B)*(.0005+.0003+.02*v[t]); B=.5*s*E
        if gw[t]!=gl or abs(G-.5*gw[t]*E)>.02*E: c+=abs(.5*gw[t]*E-G)*.0005; G=.5*gw[t]*E; gl=gw[t]
        E-=c; rec[t]=E
    e=pd.Series(rec); e=e.reindex(pd.date_range(e.index[0],e.index[-1])).ffill(); x=e.pct_change().fillna(0); return x[x.index>=start]
def st(x):
    e=(1+x).cumprod(); return dict(ret=100*(e.iloc[-1]**(365/len(x))-1),fall=100*(1-e/np.maximum(e.cummax(),1)).max(),worst_day=-100*x.min(),n=len(x),last=str(x.index[-1].date()))
if __name__=='__main__':
    D={}
    for nm,s0 in (('20','2020-01-01'),('15','2015-10-01')):
        D['orig',nm]=original(Wm,s0); D['orig200',nm]=original(W2,s0)
        D['ref',nm],c1=refined(Wm,s0); D['ref200',nm],c2=refined(W2,s0); D['full',nm],c3=refined(W2,s0,True)
        D['ftrend',nm]=fundtrend(s0); print(nm,'costs',c1,c2,c3)
    D['ref_real','20'],_=refined(Wm,'2020-01-01',F=None)
    bill=(TB-.0025)/365
    f=D['ftrend','20']; i=f.index; D['core','20']=.6*f+.2*resv.reindex(i).fillna(0)+crash.reindex(i).fillna(0)+.1*bill.reindex(i)
    x=D['ref200','20']; D['rival','20']=.58*x+.42*bill.reindex(x.index)
    out={}
    for k,x in D.items():
        x=x[x.index<=pd.Timestamp('2025-06-26')]; assert x.index.max()<CUT; out['_'.join(k)]=st(x)
    print(pd.DataFrame(out).T.to_string())
    json.dump(out,open(O+(sys.argv[1] if len(sys.argv)>1 else 'past_blind.json'),'w'),indent=1)
    pd.DataFrame({'_'.join(k):x[x.index<=pd.Timestamp('2025-06-26')] for k,x in D.items()}).to_csv(O+'own_daily.csv',float_format='%.8f',index_label='date')
