import sys; part=sys.argv[1]; sys.path.insert(0,'/home/user/mint/research/bottle2/gold')
from load import *
R=np.random.default_rng(5)
p=pd.read_parquet('/tmp/e8/raw/refine_safe/paxg_1h.parquet').c; p=p[p.index<END]
rd=lambda f:(lambda x:x[x.index<END].close)(pd.read_csv(f,index_col=0,parse_dates=True))
bu,bc=rd('/tmp/ext/binance_btcusdt_1h.csv'),rd('/tmp/ext/coinbase_btcusd_1h.csv'); usdt=(bc/bu).reindex(p.index).rolling(3,min_periods=1).median().ffill().clip(.95,1.05)
usdt.index=usdt.index+pd.Timedelta('1h'); usdt=usdt.reindex(p.index,method='ffill').ffill().bfill(); P=(p*usdt); h=hold(); g=px('GLD').close; oz=h.ozps.reindex(g.index).ffill(); G=(g/oz)['2020-08-28':]
def at(s,days,hh,shift): # price at hh:mm New York on the days; bar stamped by opening hour, shift=1 -> last bar closed by then
    t=(pd.DatetimeIndex(days)+pd.Timedelta(hh)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None).as_unit('ns'); s=s.copy(); s.index=s.index.as_unit('ns'); return pd.Series(s.reindex(t-pd.Timedelta(hours=shift),method='ffill',tolerance=pd.Timedelta('3h')).values,index=days)
if __name__=='__main__' and part=='align':
    for sh in(-1,0,1,2): q=np.log(at(P,G.index,'16h',sh)).diff(); print('bar opening',sh,'h before 16:00: link with GLD day',round(q[:'2023'].corr(np.log(G).diff()[:'2023']),3))
    print('tether',usdt[:'2023'].describe())
def pick(x): return x[:'2023-12-31'] if part=='dev' else x['2024-01-01':]
if __name__=='__main__' and part in('dev','exam'):
    A=at(P,G.index,'16h',0); d=np.log(A/G); dn=np.log(at(p,G.index,'16h',0)/G)
    med=d.rolling(60,min_periods=30).median(); x=d-med; X=pick(pd.DataFrame(dict(x=x,x1=x.shift(-1),d=d,d1=d.shift(-1),u=np.log(at(usdt,G.index,'16h',0)))).dropna())
    print(part,'days',len(X),'gap from gold, mean %.2f%% swing %.2f%%, from 60-day middle %.2f%%'%(100*X.d.mean(),100*X.d.std(),100*X.x.std()),'share beyond .5%% %.2f'%(X.x.abs()>.005).mean())
    def hl(q): b=np.polyfit(q.x,q.x1,1)[0]; return b
    b0=hl(X); mo=X.index.to_period('M'); un=mo.unique(); gr={k:X[mo==k] for k in un}; bs=[hl(pd.concat([gr[un[j]] for j in R.integers(0,len(un),len(un))])) for _ in range(500)]
    H=lambda b:np.log(.5)/np.log(np.clip(b,1e-6,.9999)); print(' half-life %.1f days (%.1f to %.1f)'%(H(b0),*[H(q) for q in np.percentile(bs,[2.5,97.5])]))
    for i in(1,3,5,10,20): q=pick(pd.concat([x,x.shift(-i)],axis=1).dropna()); print('  after',i,'days share of gap left %.2f'%np.polyfit(q.iloc[:,0],q.iloc[:,1],1)[0],end=';')
    rp=A.pct_change(); rg=px('GLD').close.reindex(G.index).pct_change()
    def trade(th,side='both',lag=1,cost=.0012,T=20,ref='med'):
        z=(x if ref=='med' else d).values; n=len(z); w=np.zeros(n); s=0;t=0;E=0
        for i in range(n):
            if s==0 and z[i]==z[i]:
                if z[i]<-th and side!='sell': s=1;t=i
                elif z[i]>th and side!='buy': s=-1;t=i
            elif s!=0 and (s*z[i]>=0 or i-t>=T): s=0
            w[i]=s
        w=pd.Series(w,G.index).shift(lag).fillna(0); wp=w.shift(1).fillna(0); r=wp*(rp-rg)-(w-wp).abs()*cost-wp.abs()*.003/252; return r.fillna(0),wp
    def rep(nm,a):
        r,w=a; r,w=pick(r),pick(w); m=r.groupby(r.index.to_period('M')).sum(); eq=(1+r).cumprod(); print('  %-34s pace over bills %+5.2f (%.2f) Sharpe %+.2f fall %.1f worst month %.1f in market %.2f trades %d'%(nm,25200*r.mean(),1200*m.std()/len(m)**.5,r.mean()/(r.std()+1e-12)*252**.5,100*(1-eq/eq.cummax()).max(),100*m.min(),w.abs().mean(),(w.diff().abs()>0).sum()/2))
    print()
    for sd in('both','buy','sell'): rep('main .5% '+sd,trade(.005,sd))
    rep('main free of cost',trade(.005,cost=0)); rep('double cost',trade(.005,cost=.0024)); rep('one more day',trade(.005,lag=2)); rep('same moment (impossible-ish)',trade(.005,lag=0))
    for th in(.003,.008,.012): rep('beyond %.1f%%'%(100*th),trade(th)); rep('  buy only',trade(th,'buy'))
    rep('against zero, buy only .5%',trade(.005,'buy',ref='z'))
    # shifted clue
    sh=[]; r0=pick(trade(.005)[0]).mean(); x0=x.copy(); 
    for k in range(80,1100,40): x=pd.Series(np.roll(x0.values,k),x0.index); sh.append(pick(trade(.005)[0]).mean()*25200)
    x=x0; print('  shifted copies pace %.2f sd %.2f'%(np.mean(sh),np.std(sh)))
    A17=at(P,G.index,'17h',0); r17=A17.pct_change()
    def t17(th,side='both',cost=.0012): _,wp=trade(th,side,lag=0); w=wp.shift(-1).fillna(0); return wp*(r17-rg)-(w-wp).abs()*cost-wp.abs()*.003/252,wp
    for th in(.003,.005,.008,.012): rep('R6 one hour later, %.1f%%'%(100*th),t17(th)); rep('   buy',t17(th,'buy')); rep('   sell',t17(th,'sell'))
    rep('R6 .5% double cost',t17(.005,cost=.0024))
    # planted: token gap closes .15% more a day in our favour while held
    r,w=trade(.005); y=pick(r+w.abs()*.0004); m=y.groupby(y.index.to_period('M')).sum(); print('  planted +.04%% a held day: pace %.2f (%.2f)'%(25200*y.mean(),1200*m.std()/len(m)**.5))
    # stress
    B=at(bc.rename(None).set_axis(bc.index+pd.Timedelta('1h')),G.index,'16h',0); br=np.log(B).diff(); s=pick(pd.DataFrame(dict(br=br,x=x,ch=x.diff(),n1=x.shift(-1)-x,n5=x.shift(-5)-x)).dropna()); q=s[s.br<-.07]; print(' coin stress days',len(q),'gap change that day %+.2f%%'%(100*q.ch.mean()),'all days sd %.2f%%'%(100*s.ch.std()),'next day %+.2f%% five days %+.2f%% (sd %.2f)'%(100*q.n1.mean(),100*q.n5.mean(),100*q.n5.std()/max(len(q),1)**.5)); q=s[s.br>.07]; print(' coin jump days',len(q),'gap change %+.2f%%'%(100*q.ch.mean()))
    for nm,t in(('gap swing, days 16:00',x),): pass
    # weekend
    gc=px('GCF'); gl=px('GLD'); D=G.index; ok=pd.Series(np.r_[np.diff(D.values)/np.timedelta64(1,'D'),0],D); fri=D[(ok>=3).values]; mon=pd.DatetimeIndex([D[D.get_loc(f)+1] for f in fri]); sun=mon-pd.Timedelta('1D')
    f16=A[fri].values; s17=at(P,sun,'17h',0).values; s19=at(P,sun,'19h',0).values; m9=at(P,mon,'9h',0).values; m10=at(P,mon,'10h',0).values; m16=A[mon].values; adj=(oz[mon]/oz[fri].values).values
    W=pd.DataFrame(dict(wk=np.log(s17/f16),gop=np.log(gl.open[mon].values/gl.close[fri].values/adj),goc=np.log(gl.close[mon].values/gl.open[mon].values),gco=np.log(gc.open.reindex(mon).values/gc.close.reindex(fri).values),gcc=np.log(gc.close.reindex(mon).values/gc.open.reindex(mon).values),p_m9=np.log(m9/s17),after=np.log(m16/m10),gap=x[fri].values,p1916=np.log(m16/s19),p10=np.log(m10/f16)),index=mon); W=pick(W).dropna()
    def lk(a,b): c=rc(a,b); return '%+.2f (%.2f)'%(c,1/len(a)**.5)
    rc=lambda a,b:pd.Series(np.asarray(a)).corr(pd.Series(np.asarray(b)),method='spearman')
    print(' weekends',len(W),'token swing Fri-Sun %.2f%%, GLD open swing %.2f%%'%(100*W.wk.std(),100*W.gop.std()),'\n  token weekend -> GLD Monday open',lk(W.wk,W.gop),'slope %.2f'%np.polyfit(W.wk,W.gop,1)[0],'with Friday gap added',lk(W.wk+W.gap,W.gop),'-> GC open',lk(W.wk,W.gco))
    print('  left after the open: GLD open-close',lk(W.wk,W.goc),'GC open-close',lk(W.wk,W.gcc),'unfilled part (wk-gco) -> GC open-close',lk(W.wk-W.gco,W.gcc))
    q=W.wk.abs()>.004; pay=np.sign(W.wk)*W.gcc; print('  W1 chase on GC open when token moved >.4%%: n=%d pay %.2f%% (%.2f) before .04%% cost'%(q.sum(),100*pay[q].mean(),100*pay[q].std()/q.sum()**.5))
    ov=W.p10-W.gop; h_=-np.sign(ov)*(W.after-W.goc); q=ov.abs()>.004; print('  W2 fade token over-move at 10:00 against GLD: n=%d pay %.2f%% (%.2f) before .24%% cost'%(q.sum(),100*h_[q].mean(),100*h_[q].std()/max(q.sum(),1)**.5))
    # planted check: add 0.3%% extra return per trade day
