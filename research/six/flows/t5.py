from t1 import *
B=pd.read_parquet('/tmp/bk/um/h.parquet',columns=['t','c','v','s']); B['s']=B.s.astype(str); C=B.pivot_table(index='t',columns='s',values='c').sort_index(); Vv=B.pivot_table(index='t',columns='s',values='v').reindex(C.index)
I=pd.date_range(C.index[0],C.index[-1],freq='h'); C=C.reindex(I); Vv=Vv.reindex(I); L=np.log(C); L.index=I+pd.Timedelta('1h') # price at the hour's end
bad=[c for c in L if c[:-4] in ('USDC','BTCDOM','DEFI','PAXG','XAU','BTCST')or not c.endswith('USDT')]; L=L.drop(columns=bad); R=L.diff(); R=R.where(R.abs()<.5); q=R['BTCUSDT']
var=q.rolling(720).var(); beta=(R.mul(q,axis=0).rolling(720,min_periods=600).mean().sub(R.rolling(720,min_periods=600).mean().mul(q.rolling(720).mean(),axis=0))).div(var,axis=0).shift(24)
E=R.sub(beta.mul(q,axis=0)); E=E.sub(E.drop(columns='BTCUSDT').median(axis=1),axis=0); M=Vv.rolling(720,min_periods=600).mean().shift(24); M.index=L.index; ok=(M[E.columns]>1e6/24*5)&beta.notna(); cum=E.fillna(0).cumsum()
def run(H,days=D):
    t=(pd.DatetimeIndex(days)+pd.Timedelta(hours=H)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); t=t[(t>=I[800])&(t<=cum.index[-1])]; now=cum.reindex(t); a=cum.reindex(t-pd.Timedelta('1h')); x=a-now.shift().values; y=now-a.values; x.index=y.index=t; K=ok.reindex(t)&E.reindex(t).notna()
    s=(np.sign(x)*y).where(K).drop(columns='BTCUSDT'); return s
T=[]
for H in range(24):
    s=run(H); d=s.mean(axis=1).dropna(); a=d[:'2023-06-26']; f=d['2023-06-27':]; f=f[odd(f.index)]; T.append((H,m(a),m(f)))
    if H==16: e=s.ETHUSDT.dropna()['2023-06-27':]; e=e[odd(e.index)]; print('16:00 NY coins a day',s.notna().sum(axis=1).median(),'before',m(a),'fund era odd',m(f),'half',m(f[:len(f)//2]),m(f[len(f)//2:]),'| Ether own move since 23 Jul 2024',m(e['2024-07-23':]))
print(' | '.join(f'{h}: {a} / {f}' for h,a,f in T))
