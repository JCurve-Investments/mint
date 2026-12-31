import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/next1/review']
from d_coins import *
R,T=pd.read_pickle(fn); t0=pd.Timestamp('2018-07-01'); J=pd.date_range(t0,'2025-06-30 12:00',freq='6h'); J=J[:len(J)//4*4]; DD=J[::4]
tb=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(tb,errors='coerce').dropna(); rf=(tb.reindex(pd.date_range('2017-10-01','2025-06-30'),method='ffill')/100-.0025).clip(lower=0).reindex(J.normalize()).values/1460
names=sorted({k for x in T.values() for k in x}); f=pd.read_parquet('/tmp/refraw/e8/raw/mind/funding.parquet'); f['k']=f.s.astype(str).str.replace(r'^1000(000)?','',regex=True).str[:-4]; f=f[f.k.isin(names)]; f['t']=pd.to_datetime(f.t,unit='s').dt.floor('6h'); FU=f.groupby(['t','k']).f.sum().unstack().reindex(J).fillna(0)
Wt,Rt,Vt={}, {}, {}; info=[]
for k in names:
    x,last=R[k]; w=x.w.where(x.a,0.); r=x.r.copy(); bad=~(x.a&x.b); info.append((k,int(bad.sum()),r[bad].abs().max() if bad.any() else 0)); r[bad]=0.
    if last<pd.Timestamp('2025-06-29'): r.iloc[-1]=-.30; w.iloc[-1]=x.w.iloc[-2]
    Wt[k],Rt[k],Vt[k]=w,r,x.v
mk=lambda X:pd.DataFrame(X).reindex(J).fillna(0.); W,Rr,Vv=mk(Wt),mk(Rt),mk(Vt); FU=FU.reindex(columns=W.columns).fillna(0)
bp=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True).close; bp.index=(bp.index+pd.Timedelta('1h')); bp=bp[~bp.index.duplicated()].reindex(pd.date_range('2016-10-01',J[-1]+pd.Timedelta('6h'),freq='h')).ffill()[::6]; bw,bv=spec.weights(dict(asset='btc',p=np.r_[bp.values])); b=pd.DataFrame(dict(w=bw['E1'],v=bv,r=bp.values[1:]/bp.values[:-1]-1),index=bp.index[:-1]).reindex(J)
def c0(cost=.0008): return (b.w*b.r-b.w.diff().abs().fillna(0)*(cost+.02*b.v)).values+(1-b.w.values)*rf
def held(n,W=W,pick=None,strict=False):
    ok=np.zeros(W.shape,bool); cols={k:i for i,k in enumerate(W.columns)}
    for t in T:
        if t<t0: continue
        L=T[t][:n] if pick is None else pick(t); m=(J>=t)&(J<t+pd.offsets.MonthBegin(1)); ok[np.ix_(m,[cols[k] for k in L])]=True
    w=W.values; h=np.zeros_like(w); l=np.zeros(w.shape[1])
    for i in range(len(J)): l=np.where(ok[i],w[i],0. if strict else np.minimum(l,w[i])); h[i]=l
    return h
def pay(h,n,cost=1.,fund=False,W0=None):
    s=h.sum(1)/n; x=(h*Rr.values).sum(1)/n-(np.abs(np.diff(h,axis=0,prepend=0))*(.001+.02*Vv.values)*cost).sum(1)/n+(1-s)*rf
    return x-(h*FU.values).sum(1)/n if fund else x
day=lambda x:pd.Series(np.prod(1+x.reshape(-1,4),1)-1,DD); r0=day(rf); gd=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).e1.reindex(DD).fillna(0)
B=day(c0()); WN=((t0,END),(t0,pd.Timestamp('2021-12-31')),(pd.Timestamp('2022-01-01'),END))
def cmp(x,y,w):
    x,y,r=[z.loc[w[0]:w[1]] for z in(x,y,r0)]; a,c=x-r,y-r; d=a*c.std()/a.std()-c; q=[d.values[i:i+91].mean() for i in range(0,len(d)-45,91)]; return 36525*d.mean(),36525*np.std(q,ddof=1)/len(q)**.5
def show(n,c,s=.5):
    c=c if isinstance(c,pd.Series) else day(c)
    m=(1-s)*B+s*c; print(f'{n:44s}',' | '.join('%+.1f (%.1f)'%cmp(m,B,w) for w in WN),' MINT ',' | '.join('%+.1f (%.1f)'%cmp(.5*m+.5*gd,.5*B+.5*gd,w) for w in WN),' coins ratio %.2f'%((c-r0).mean()/(c-r0).std()*365.25**.5))
if __name__=='__main__':
    h=held(10); H=pd.DataFrame(h,J,W.columns); e=lambda x:(x-r0).mean()/(x-r0).std()*365.25**.5; print('C0 ratio %.2f mean %.1f'%(e(B),36525*B.mean()))
    print('gap bars with a held coin:',[(k,n,round(z,2)) for k,n,z in info if n>1 and H[k].max()>0]); dead=[(k,str(R[k][1])[:10],round(H[k].iloc[max(0,J.get_indexer([R[k][0].index[-1]],method='ffill')[0]-1)],2)) for k in names if R[k][1]<pd.Timestamp('2025-06-29') and H[k].max()>0]; print('ended coins, wanted at the end:',dead)
    z=(H*Rr); j=z.stack().sort_values(); print('largest single payments',(100*j.tail(6)).round(1).to_dict(),(100*j.head(4)).round(1).to_dict())
    raw=0
    for k in names: x=R[k][0]; bad=~(x.a&x.b); hk=H[k].reindex(x.index).fillna(0); wr=x.w.reindex(J).fillna(0); raw+=(x.w*x.r*bad)[x.index>=t0].sum()/10 if H[k].max()>0 else 0
    print('sum of pay thrown away by the gap rule (all coins ever held, own weight, points in total over 7 years): %.1f'%(100*raw))
    show('MAIN ten',pay(h,10)); show(' same, funding charged since 2020',pay(h,10,fund=True)); show(' no costs',pay(h,10,0.)); show(' must sell when off the list',pay(held(10,strict=True),10))
    for n in(1,2,3,5,20): show(f' {n} coins',pay(held(n),n))
    show('25% in ten',pay(h,10),.25); show('10% in ten',pay(h,10),.10)
    show('ten, only while Bitcoin is on',pay(h*(b.w.values>0)[:,None],10)); 
    c=pay(h,10); u=np.where(True,1.6,1); show('ten coins at 1.8 times size (borrow at bills)',day((c-rf)*1.8+rf),.5); 
    # idle slots given to coins that are on, at most 25% each
    on=(h>0).sum(1); g=h*np.minimum(10/np.maximum(on,1),2.5)[:,None]; show('ten, idle slots shared (max 25% each)',day(pay(g,10)))
    # coins only fill Bitcoin's idle time
    fill=np.maximum(0,1-b.w.values)[:,None]; q=h*fill; x=c0()+pay(q,10)-rf; x=day(x); print('Bitcoin half untouched, ten coins in its idle money:',[('%+.1f (%.1f)'%cmp(x,B,w)) for w in WN],'inside MINT',[('%+.1f (%.1f)'%cmp(.5*x+.5*gd,.5*B+.5*gd,w)) for w in WN])
    for d in(day(pay(h,10)),): show('MAIN daily check',d)
    f_=pd.read_csv('/home/user/mint/research/next1/coins/coins_daily.csv',index_col=0,parse_dates=True); print('link with filed coins10 %.3f, mean a year mine %.1f theirs %.1f'%(f_.coins10.corr(day(pay(h,10))),36525*day(pay(h,10)).mean(),36525*f_.coins10.mean()),'my C0 against theirs %.4f'%f_['C0 Bitcoin'].corr(B))
