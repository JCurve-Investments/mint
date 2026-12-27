"""The registered yardstick for B (ordinary return given up, against a rival sized to the same fall in the crash family), which table2.swap cannot run (KeyError: version 2 has no B3); and link against advantage over the 24 hidden worlds"""
import sys; sys.path.insert(0,'/home/user/mint/research/preserve'); from table2 import *
D=load('exam'); D=D[D.ver!='2']; g0=np.random.default_rng(3); pd.set_option('display.width',220)
A={(v,f,n):g.set_index(['world','h'])[['ret','fall']].sort_index() for (v,f,n),g in D.groupby(['ver','fam','name'])}
def sw(v,n,rw,ih):
    o=[]
    for S in(['base','k85','k70','k50','k35'],['base','kb80','kb60','kb40']):
        q=lambda f,m,c:A[v,f,m][c].values.reshape(6,200)[rw][:,ih]
        c=np.median(q('calm_crash',n,'fall')); F=[np.median(q('calm_crash',s,'fall')) for s in S]; o.append(np.mean([q(f,n,'ret').mean()-at(c,F,[q(f,s,'ret').mean() for s in S]) for f in('ordinary','false_starts','recovery')]))
    return min(o)
for v in '346':
    for n in('B3','B4','B5'):
        a=sw(v,n,np.arange(6),np.arange(200)); b=[sw(v,n,g0.integers(0,6,6),g0.integers(0,200,200)) for _ in range(200)]; print(v,n,'ordinary return against the better rival with the same crash fall %.3f (%.3f)'%(a,np.std(b)),'crash fall change %.2f'%(np.median(A[v,'calm_crash',n].fall)-np.median(A[v,'calm_crash','base'].fall)))
sys.argv=['x']; from own import *; import bank
def bins(p):
    v=eng.evol(p); z=np.full(len(p),np.nan); z[30:]=(p[30:]/p[:-30]-1)/(v[30:]*30**.5); y=np.r_[p[1:]/p[:-1]-1,np.nan]/v; ok=np.isfinite(z)&np.isfinite(y)&(np.arange(len(p))>60); return z[ok],np.clip(y[ok],-8,8)
L,mk,fam=bank.get('exam'); T=pd.read_csv('/home/user/mint/research/preserve/out/exam.csv',dtype=dict(ver=str)); T=T[T.name.isin(['A2','A3','A4','F1'])].pivot(index='cell',columns=['ver','name'],values='adv'); R={}; Q={k:[[],[]] for k in 'HKPA'}
for w in L:
    Z=[[],[]]
    for h in range(28):
        z,y=bins(mk(w,h)[0].p[::24][S0-60:]); Z[0].append(z); Z[1].append(y); Q['HKPA'[h%4]][0].append(z); Q['HKPA'[h%4]][1].append(y)
    z,y=map(np.concatenate,Z); R[w]=(100*(y[z>1].mean()-y[(z>0)&(z<=1)].mean()),100*y[z>0].mean())
print('link by mechanism',{k:round(100*(np.concatenate(y)[np.concatenate(z)>1].mean()-np.concatenate(y)[(np.concatenate(z)>0)&(np.concatenate(z)<=1)].mean()),1) for k,(z,y) in Q.items()})
R=pd.DataFrame(R,index=['link','pay']).T; print(R.round(1).T.to_string())
for c in(('3','A2'),('3','A4'),('6','A2'),('6','A3'),('6','F1')):
    y=T[c].reindex(R.index).values; X=np.c_[np.ones(24),R.link]; b,*_=np.linalg.lstsq(X,y,rcond=None); e=y-X@b; s=(e@e/22*np.linalg.inv(X.T@X)).diagonal()**.5; print(c,'advantage = %.2f (%.2f) + %.3f (%.3f) x link'%(b[0],s[0],b[1],s[1]),'corr %.2f'%np.corrcoef(R.link,y)[0,1])
