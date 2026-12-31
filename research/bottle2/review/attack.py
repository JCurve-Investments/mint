import sys; from s2rev import *
ex=sys.argv[1]; O=load(ex); x=signal(O); t,p,q,sold=trades(ex); D=O.index; G=O.G
# a) clock: link of the token's daily change with GLD's, by hour offset, winter and summer apart
su=np.array([d.tz_localize('America/New_York').dst()!=pd.Timedelta(0) for d in D])
for off in(-3,-2,-1,0,1,2):
    T0=(ny(D,'16:00:00')+pd.Timedelta(hours=off)).as_unit('ms').astype('int64').values; i=np.searchsorted(t,T0,'left')-1; P=pd.Series(np.where(i>=0,p[i],np.nan),D); a=np.log(P*O.u16).diff(); g=np.log(G).diff(); o=np.isfinite(a)&np.isfinite(g); print('clock',off,'winter %.3f summer %.3f'%(a[o&~su].corr(g[o&~su]),a[o&su].corr(g[o&su])))
print('ounces: same-day less day-before figure, max difference %.4f%%'%(100*np.log(O.Glook/G).abs().max()))
h=pd.read_excel('/tmp/bk/gld_holdings.xlsx',sheet_name='US GLD Historical Archive').iloc[:,[0,4,6]]; h.columns=['d','iv','pr']; h['d']=pd.to_datetime(h.d,format='%d-%b-%Y',errors='coerce'); h=h[h.d<END].dropna(subset=['d']).set_index('d'); pr=pd.to_numeric(h.pr.astype(str).str.replace('%',''),errors='coerce'); iv=pd.to_numeric(h.iv.astype(str).str.replace(r'[$,]','',regex=True),errors='coerce').reindex(D); f=np.log(O.gld/iv); print('fund against its own gold value at 16:15: swing %.2f%%, link with gap %.2f; swing of token gap measured on that value %.2f%%'%(100*f[f.abs()<.05].std(),x.corr(f.where(f.abs()<.05)),100*(x+(f-f.rolling(60,min_periods=30).median())).where(f.abs()<.05).std()))
print('stale: age of the 16:00 trade on entry days, minutes', O.age16[x<-.005].describe(percentiles=[.5,.95])[['50%','95%','max']].round(1).to_dict(),'gap swing on fresh (under 1 min) %.2f%%, others %.2f%%'%(100*x[O.age16<1].std(),100*x[O.age16>=1].std()))
u=np.log(O.u16) if ex=='bin' else pd.Series(0.,D); print('tether link with gap: levels %.2f; tether swing %.2f%%'%(x.corr(u),100*u.std()) if ex=='bin' else '')
# who moves next, per 1% gap
T=np.log(O.mid17*O.u17); lg=np.log(O.gld/ (O.gld/O.G))
for a,b in(('2020','2022'),('2023','2025')):
    z=pd.DataFrame(dict(x=x,tok=T.shift(-3)-T,gold=lg.shift(-3)-lg))[a:b].dropna(); se=lambda y:(lambda b:(b,(y-b*z.x).std()/z.x.std()/len(z)**.5*3**.5))(np.polyfit(z.x,y,1)[0]); print(a,b,'next 3 days per 1%% gap: token %+.2f (%.2f), gold %+.2f (%.2f), difference %+.2f (%.2f)'%(*se(z.tok),*se(z.gold),*se(z.tok-z.gold)))
# b) spreads and fills
for y,k in O.groupby(O.index.year):
    dv=(p*q)[(t>=pd.Timestamp(y,1,1).value//10**6)&(t<pd.Timestamp(y+1,1,1).value//10**6)].sum()/ (365 if y not in(2020,2025) else (125 if y==2020 else 181))/1e6
    e=lambda s,X:(1 if s=='b' else -1)*np.log(k[f'{s}17_{X}']/k.mid17)*100
    print(y,'volume a day $%.2fm'%dv,'half gap of last buy/sell %.3f%%'%(100*k.hs17.median()),'| cost over the middle buying',' '.join('$%dk %.3f/%.3f (95%% %.2f)'%(X,e('b',X).median(),e('b',X).mean(),e('b',X).quantile(.95)) for X in(1,5,25)),'| selling',' '.join('%.3f/%.3f'%(e('s',X).median(),e('s',X).mean()) for X in(1,5,25)),'| minutes to buy',' '.join('%.1f (95%% %.0f)'%(k[f'wb17_{X}'].median(),k[f'wb17_{X}'].quantile(.95)) for X in(1,5,25)),'| not filled in 4h',' '.join('%.1f%%'%(100*k[f'b17_{X}'].isna().mean()) for X in(1,5,25)))
c=x<-.005; print('on cheap days: buying over the middle $1k %.3f%% $5k %.3f%% $25k %.3f%%'%tuple(100*np.log(O[f'b17_{X}']/O.mid17)[c].mean() for X in(1,5,25)),'; token move 16-17h on cheap days %.2f%%'%(100*np.log(O.mid17*O.u17/O.mid16/O.u16)[c].mean()))
# d) which trades
r,s,tr,_=run(O,x); tr['day']=O.index[tr.i]; tr['end']=O.index[tr.out]; b=np.log(pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True).close[lambda z:z.index<END].resample('1D').last()); tr['btc5']=[100*(b.asof(d)-b.asof(d-pd.Timedelta(days=5))) for d in tr.day]; tr['gold5']=[100*(np.log(G).loc[:d].iloc[-1]-np.log(G).loc[:d].iloc[-6]) for d in tr.day]; tr['pct']=100*tr.g/tr.w; tr['teth']=[100*np.log(O.u16[d]) for d in tr.day]; print(tr[['day','end','x','pct','w','btc5','gold5','teth']].round(3).to_string())
E2=E.e1.reindex(r.index); print('link with E1 gold %.2f'%r.corr(E2),'gains apart by Bitcoin 5-day fall over 10%%: %.2f%% of all gain in %d of %d'%(100*tr.g[tr.btc5<-10].sum()/tr.g.sum(),(tr.btc5<-10).sum(),len(tr)))
# fading
for y in range(2020,2026): k=x[str(y)]; print(y,'swing of gap %.2f%%, share under -.5%% %.2f, E1-held days'%(100*k.std(),(k<-.005).mean()),int((O.held[str(y)]>0).sum()),'|',end=' ')
