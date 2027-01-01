import m2,pickle; from m2 import *
U,C,B=pickle.load(open('/tmp/payers/m2.pkl','rb'))
v=pd.concat([pd.read_parquet(P+k+'.parquet',columns=['t','s','v']) for k in('cm','um')]); v=v[v.s.str.contains('_2')]; v['d']=pd.to_datetime(v.t//86400*86400,unit='s'); V=v.groupby(['s','d']).v.sum()
def vol(c,x):  # contract size 10 dollars (BTC 100) for coin contracts; coins for dollar contracts
    q=V.reindex(pd.MultiIndex.from_arrays([x.c,x.index-pd.Timedelta(days=1)])).values; return q
def lagrun(x,lag):
    r=run(x,7,.08); pos=r.pos.shift(lag).fillna(0); turn=(pos-pos.shift().fillna(0)).abs(); roll=(x.c!=x.c.shift())&(pos!=0)&(pos.shift()==pos); t=tb.reindex(x.index,method='ffill')/365; return pd.DataFrame(dict(pos=pos,net=pos*x.A-.0005*(2*turn+2*roll)-.5*t*pos.abs(),g=pos*x.A,turn=turn,fund=-pos*x.f,px=-pos*(x.b-x.a)))
def sh(nm,R,k='net',per='M'): m=pd.concat([r[k] for r in R],axis=1).mean(axis=1).fillna(0); return '%s %+.2f (%.2f)'%(nm,*st(m,per))
for nm,X,a in(('BTC ETH exam',U,'2023'),('eight coins',C,None),('eight 2023 on',C,'2023')):
    xs={c:x[a:] for c,x in X.items()}; print('==',nm)
    for lag in(0,1,2): R=[lagrun(x,lag) for x in xs.values()]; print('  delay',lag,'days',sh('net',R),sh('quarter errors',R,'net','Q'),sh('gross',R,'g'),sh('funding part',R,'fund'),sh('price part',R,'px'),'turns/yr %.0f'%(365*np.mean([r.turn.mean() for r in R])))
    for sg,l in((1,'collect fixed'),(-1,'collect floating')): R=[lagrun(x,0).assign(net=lambda r:r.net.where(r.pos==sg,0)) for x in xs.values()]; print('  ',l,sh('net',R),'in %.2f'%np.mean([(r.pos==sg).mean() for r in R]))
    R=[]
    for c,x in xs.items():
        q=vol(c,x)*(10 if X is C else x.index.map(lambda d:1).values*(40000 if c=='BTC' else 2500)); r=lagrun(x,0); R.append(r.assign(net=r.net.where(q>1e6,0))); print('    ',c,'median $m a day %.2f'%(np.nanmedian(q)/1e6),'share of days over 1m %.2f'%np.nanmean(q>1e6),end='')
    print('\n   only after days over $1m:',sh('net',R))
print('== DESIGN TWO hold to delivery')
def hold(x,c=.0005,need=.006):
    fl=x.f.shift(1).rolling(7).mean()*365; e=(x.fix-fl); pos=pd.Series(0.,x.index); cost=pos.copy(); n=[]
    for k,g in x.groupby('c'):
        o=e[g.index]*g['T']/365; z=o[(o.abs()>need)&(g['T']>=30)]
        if not len(z): continue
        i=z.index[0]; s=np.sign(z.iloc[0]); u=g.index[g.index>=i]; pos[u]=s; cost[u[0]]+=2*c; cost[u[-1]]+=c+.00015; n.append((k,i.date(),s))
    t=tb.reindex(x.index,method='ffill')/365; return pd.DataFrame(dict(pos=pos,net=pos*x.A-cost-.5*t*pos.abs(),net2=pos*x.A-2*cost-.5*t*pos.abs())),n
import sys
def noroll(k,coins): m2.D[k]=load(k); return {c:series(k,c,30,0) for c in coins}
U2=noroll('um',['BTC','ETH']); C2=noroll('cm',list(C))
for nm,X,a,b in(('BTC ETH 2021-22',U2,None,'2022-12-31'),('BTC ETH exam',U2,'2023',None),('eight coins',C2,None,None),('eight 2023 on',C2,'2023',None)):
    Z=[hold(x[a:b]) for x in X.values()]; R=[z[0] for z in Z]; m=pd.concat([r.net for r in R],axis=1).mean(axis=1); print(nm,sh('net',R),sh('double',R,'net2'),sh('quarters',R,'net','Q'),'trades',sum(len(z[1]) for z in Z),'collect fixed',sum(q[2]>0 for z in Z for q in z[1]),'in %.2f'%np.mean([r.pos.abs().mean() for r in R]),'each',[round(st(r.net)[0],1) for r in R],(100*m.groupby(m.index.year).sum()).round(1).to_dict())
