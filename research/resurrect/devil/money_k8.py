"""Devil's advocate, CARRY-K8 at equal risk, against cash that earns T-bills, by year; and the carry already inside MINT's best system."""
from money_inv1 import *
O={}; Q='/home/user/wt/ee9zkn/research/hybrid/carry/out/'; h=pd.read_csv(Q+'hybf_btc.csv',index_col=0,parse_dates=True); s=pd.read_csv(Q+'sleeve_btc.csv',index_col=0,parse_dates=True); assert max(h.index.max(),s.index.max())<END
y=h.net.reindex(s.index).fillna(0); cx,b0=s.cx_net.astype(float),s.b0_net.astype(float)
tb=pd.read_csv(R+'t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(tb,errors='coerce').dropna(); tb=tb[tb.index<END]; tb=(tb/36500).reindex(pd.date_range('2014-01-01','2025-06-30'),method='ffill').shift(1).fillna(0); t=tb.reindex(s.index)
bb=lambda d:[round(float(36500*d.mean()),2),round(float(boot([d.values],lambda a:a).std()*36500),2)]; P=dict(all=slice(None),since2022=slice('2022',None),y2024=slice('2024',None),last12m=slice('2024-07-01',None))
k=(y+cx); k0=(y+b0); O['raw gain of one book, CARRY-2 and BC']={n:[bb(cx[z]),bb(b0[z])] for n,z in P.items()}
O['equal risk, hybrid idle cash earning 0']={n:eq(y[z],k[z]) for n,z in P.items()}
idle=(1-h.held.abs().reindex(s.index)).clip(0,1); hy=y+idle*(t-.0025/365).clip(lower=0); full=y+(t-.0025/365).clip(lower=0)
O['equal risk, against hybrid + T-bills on idle share']={n:eq(hy[z],k[z]) for n,z in P.items()}; O['equal risk, against hybrid + T-bills on all cash (futures margin)']={n:eq(full[z],k[z]) for n,z in P.items()}
O['by year sleeve, T-bill']={int(a):[round(100*float(cx[cx.index.year==a].sum()),1),round(100*float(t[t.index.year==a].sum()),1)] for a in range(2020,2026)}
O['risk hybrid, one book']=[round(100*365**.5*float(y.std()),1),round(100*365**.5*float(k.std()),1),sh(y),sh(hy),sh(k)]
B=best['2020-07-01':]; B14=best['2015-01-01':]; core=.5*B.btc+.5*B.gold; t2=tb.reindex(B.index)
O['inside best system: carry part a year, T-bill, by year']={int(a):[round(100*float(B.carry[B.index.year==a].sum()),1),round(100*float(t2[t2.index.year==a].sum()),1)] for a in range(2020,2026)}
O['inside best: value of its funding book, equal risk, against same without it (cash 0)']={n:eq(core[z],(core+.5*B.carry)[z]) for n,z in P.items()}
O['same, against T-bills on that half']={n:eq((core+.5*t2)[z],(core+.5*B.carry)[z]) for n,z in P.items()}
O['adding CARRY-2 sleeve instead of its own book']={n:eq((core+.5*B.carry)[z],(core+.5*cx)[z]) for n,z in P.items()}
f=pd.read_parquet(R+'t3/funding.parquet'); f=f[f.s=='BTCUSDT'].copy(); f.index=pd.to_datetime(f.t,unit='s'); assert f.index.max()<pd.Timestamp('2025-07-01'); O['funding a year, raw percent']={int(a):round(100*float(v.mean()*3*365),1) for a,v in f.f.groupby(f.index.year)}; O['Jan-Jun 2025, after 75% and 1% upkeep, T-bill']=[round(75*float(f.f[f.index.year==2025].mean()*1095)-1,1),round(36500*float(t[t.index.year==2025].mean()),1)]
print(json.dumps(O,indent=0,default=str))
