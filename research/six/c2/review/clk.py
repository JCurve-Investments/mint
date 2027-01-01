from my import *
# largest mean |move| minute 07:00-10:00, by year, summer vs winter, and share close
for s in ['xauusd','eurusd','spxusd','wtiusd','usdtry']:
    d=ny(s); r=(np.log(d.c/d.o).abs()*1e4); i=d.index; hm=i.hour*60+i.minute; summ=i.month.isin([4,5,6,7,8,9]); wint=i.month.isin([12,1,2])
    for nm,lo,hi in [('am',420,600),('pm',840,990)]:
        out=[]
        for y in range(2009,2026):
            for m in (summ,wint):
                k=(i.year==y)&m&(hm>=lo)&(hm<hi); 
                if k.sum()<2000: out.append('-'); continue
                g=r[k].groupby(hm[k]).mean(); b=g.idxmax(); out.append(f'{b//60}:{b%60:02d}')
        print(s,nm,' '.join(out))
d=pd.read_parquet('/tmp/g7/old/raw.parquet'); r=np.log(d.c/d.o).abs()*1e4; i=d.index; hm=i.hour*60+i.minute
print('old',i[0],i[-1])
for y in range(2004,2010):
    for mo in range(1,13):
        k=(i.year==y)&(i.month==mo)&(hm>=700)&(hm<960)
        if k.sum()<1500: continue
        g=r[k].groupby(hm[k]).mean().sort_values()[::-1][:3]; print(y,mo,[f'{b//60}:{b%60:02d}' for b in g.index],end='; ')
    print()
print('bars at 2am-wall sunday opens', i[(i.dayofweek==6)][:5])
