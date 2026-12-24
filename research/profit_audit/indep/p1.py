from core import *
px,m=btc_hourly(); print('bars',len(px),px.index[0],px.index[-1],'missing',m)
for lab in('start','end'):
    d=published(px,label=lab)
    for a,b in(W1,W2):
        x=d.loc[a:b]; print(lab,a,b,stat(x.total),'nan',x.total.isna().sum())
        for c in('btc','carry','gold'): print('   ',c,stat(x[c]))
f=funding(); print('real funding ann avg',f.mean()*3*365, len(f)); print(f.groupby(f.index.year).mean()*3*365)
