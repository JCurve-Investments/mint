"""Paired differences in the final block, p values, and F at the costs measured trade by trade (.34% a round trip instead of .52%)."""
from final import *;from scipy.stats import t as Tt
S0,E0=pd.Timestamp('2024-01-01'),pd.Timestamp('2025-06-30');g=get(a='2024-01');k,s=book(g,taker(g),start=S0,end=E0);e=extra(k.assign(sym=k.name));O={}
dly=lambda n:(pd.Series(np.asarray(n)*.005).groupby(pd.to_datetime(e.tx,unit='ms').dt.floor('D').values).sum()).reindex(s.index,fill_value=0.)
c=dly(e.b_alone-.0012);r=dly(sum(e[f'rnd{j}'] for j in range(10))/10-.0052)
for n,x in(('F',s),('F less BTC alone',s-c),('F less random times',s-r),('F at measured cost',dly(taker(e)+.0018))):
    m=x.groupby(x.index.to_period('M')).sum();td=x.mean()/x.std()*len(x)**.5;tm=m.mean()/m.std()*len(m)**.5;O[n]=dict(pts=100*x.sum()/len(x)*365.25,se=100*x.std()*len(x)**.5/len(x)*365.25,t=td,p=float(Tt.sf(td,len(x)-1)),p_month=float(Tt.sf(tm,len(m)-1)));print(n,{a:round(float(b),3) for a,b in O[n].items()})
z=s.groupby(s.index.to_period('Q')).sum()*100;print(z.round(2).to_dict());json.dump(O,open(OUT+'diffs.json','w'),indent=1,default=float)
