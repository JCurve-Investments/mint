import sys; sys.path.insert(0,'/home/user/mint/research/preserve'); import glob; from table2 import *
def L(b): return pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f'/tmp/pr/{b}_?.pkl'))])
def adv(g,n,S):
    f=g.fall.unstack('name'); r=g.ret.unstack('name'); return r[n].mean()-at(f[n].median(),f[S].median().values,r[S].mean().values)
KB=['base','kb80','kb60','kb40']; KK=['base','k85','k70','k50','k35']; es=lambda x:np.std(x,ddof=1)/len(x)**.5
E=L('exam'); T=L('train'); E['mech']=E.h%4
for v,n in(('3','A2'),('3','A4'),('3','F1'),('6','A2'),('6','A3'),('6','F1')):
    D=E[(E.ver==v)&E.name.isin([n]+KB+KK)].set_index(['world','fam','mech','h','name'])[['ret','fall']]
    a=[min(adv(g,n,KB),adv(g,n,KK)) for _,g in D.groupby('world')]; m=[min(adv(g,n,KB),adv(g,n,KK)) for _,g in D.groupby('mech')]; f=[min(adv(g,n,KB),adv(g,n,KK)) for _,g in D.groupby('fam')]; fm=[[round(min(adv(g,n,KB),adv(g,n,KK)),2) for _,g in q.groupby('mech')] for _,q in D.groupby('fam')]
    r=D.ret.unstack('name'); fl=D.fall.unstack('name'); wy=(r[n]-r.base).groupby('world').mean()
    print(v,n,'by world %.2f (%.2f) worst world %.2f'%(np.mean(a),es(a),min(a)),'| by mechanism',np.round(m,2),'(%.2f)'%es(m),'| by family',np.round(f,2),'(%.2f)'%es(f),'| below 0:',sum(x<0 for x in a),'of 24')
    D2=T[(T.ver==v)&T.name.isin([n]+KB+KK)].set_index(['world','fam','h','name'])[['ret','fall']]; t={k:round(np.mean([min(adv(g,n,KB),adv(g,n,KK)) for _,g in q.groupby('world')]),2) for k,q in D2.groupby('fam')}; tw=[min(adv(g,n,KB),adv(g,n,KK)) for _,g in D2.groupby('world')]; print('     training %.2f (%.2f)'%(np.mean(tw),es(tw)),t)
print('interpolation: a rung judged against the line between its neighbours (should be 0)')
for v in '36':
    D=E[(E.ver==v)&E.name.isin(KB+KK)].set_index(['world','h','name'])[['ret','fall']]
    print(v,'k85 %.2f'%np.mean([adv(g,'k85',['base','k70']) for _,g in D.groupby('world')]),'kb80 %.2f'%np.mean([adv(g,'kb80',['base','kb60']) for _,g in D.groupby('world')]))
print('same, at equal swing (rival = same version scaled, T-bills)')
for v,n in(('3','A2'),('3','A4'),('6','A2'),('6','A3')):
    o=[]
    for w,g in E[E.ver==v].groupby('world'):
        r=g.pivot(index='h',columns='name',values='ret').mean(); s=g.pivot(index='h',columns='name',values='sw').mean(); S=KB; i=np.argsort(s[S].values); o.append(r[n]-np.interp(s[n],s[S].values[i],r[S].values[i]))
    print(v,n,'%.2f (%.2f)'%(np.mean(o),es(o)))
print('B3 / premium: full trend and CORE, by family against less crash money (B4) and rivals')
for v in '36':
    D=E[(E.ver==v)&E.name.isin(['B3','B4']+KB+KK)].set_index(['world','fam','h','name'])[['ret','fall']]
    for fam,q in D.groupby('fam'): a=[min(adv(g,'B3',KB),adv(g,'B3',KK)) for _,g in q.groupby('world')]; r=q.ret.unstack('name'); f=q.fall.unstack('name'); print(v,fam,'%.3f (%.3f)'%(np.mean(a),es(a)),[round(float(x),2) for x in a],'typical fall change %.3f'%(f.B3.median()-f.base.median()),'return %.3f (%.3f)'%((r.B3-r.base).mean(),es((r.B3-r.base).groupby('world').mean())),'worst tenth %.2f'%(f.B3.quantile(.9)-f.base.quantile(.9)))
C=L('calm'); 
for v in '36':
    g=C[(C.ver==v)&(C.world=='cap_and_gap')].set_index(['world','h','name'])[['ret','fall']]
    for n in('A2','A3','A4','F1','B1','B2','B3','B4','B5','B6'): print(v,'reviewer A calm market',n,'%.2f'%min(adv(g,n,KB),adv(g,n,KK)),'fall %.2f'%(g.fall.unstack('name')[n].median()-g.fall.unstack('name').base.median()),end=' ; ')
    print()
print('claim 7 training + past for B1 B2 B6 A1')
for v in '36':
    for n in('A1','B1','B2','B5','B6'): D=T[(T.ver==v)&T.name.isin([n]+KB+KK)].set_index(['world','h','name'])[['ret','fall']]; a=[min(adv(g,n,KB),adv(g,n,KK)) for _,g in D.groupby('world')]; print(v,n,'%.2f (%.2f)'%(np.mean(a),es(a)),end=' ; ')
    print()
