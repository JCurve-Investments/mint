"""Question 2, second cycle (after the first look): three slopes of next-day pay on the book stood near two errors. Whole market or single coin? Halves, delay, costs. usage: q2b.py"""
src=open('/home/user/mint/research/round4/info/code/q2.py').read();exec(src[:src.index('def go(')]);O={}
x['pay']=(x.nxt/x.sdu).clip(-5,5);wd=lambda k:x.groupby('d')[k].rank(pct=True)-.5;half=x.d.median()
for a in CC:
    Xw=np.c_[tuple(wd(k) for k in B if k not in('msd','btc'))];yy=x.pay-x.groupby('d').pay.transform('mean')
    for nm,m in(('all',x.d>0),('first half',x.d<half),('second half',x.d>=half)):
        r=cl(np.c_[wd(a)[m],Xw[m]],yy[m].values,x.d[m].values);O[f'{a}, coin against coin, {nm}']=[r[0][0],r[1][0],r[2][0]]
    # whole market: daily mean of the clue
    g=x.groupby('d').agg(c=(a,'mean'),y=('pay','mean'),r1=('r1','mean'),r7=('r7','mean'),msd=('msd','first'),vr=('vr','mean'),btc=('btc','first'),v5=('v5','mean'));Z=lambda k:rk(g[k])
    for nm,m in(('all',g.index>0),('first half',g.index<half),('second half',g.index>=half)):
        r=cl(np.c_[tuple(Z(k) for k in('c','r1','r7','msd','vr','btc','v5'))][m],g.y[m].values,g.index.values[m]//14);O[f'{a}, whole market, {nm}']=[r[0][0],r[1][0],r[2][0]]
# money: long the fifth of coins with the thinnest book over volume, short the fullest; equal risk; .1% a side
x['w']=np.select([wd('size')<-.3,wd('size')>.3],[1.,-1.],0.)/x.sdu;x['w']/=x.groupby('d').w.transform(lambda v:v.abs().sum());p=x.pivot(index='d',columns='s',values='w').fillna(0);cst=(p.diff().abs().sum(axis=1))*.001;gr=(x.w*x.nxt).groupby(x.d).sum();n=gr-cst;f=lambda v:[float(v.mean()*36500),float(v.std()*365**.5*100/(len(v)/365)**.5)];O['coin against coin book, % a year on gross 1: before and after cost']=[f(gr),f(n)]
for k,v in O.items(): print(k,np.round(v,3).tolist())
save('q2b.json',O)
