from own import *; import pickle,glob
O=sum([pickle.load(open(f'/tmp/pr/for_{p}.pkl','rb')) for p in range(4)],[]); E=np.array([e for o in O if o[1]=='ev' for e in o[2]],float); print('events a history',len(E)/200,'mean LOG fall',E[:,1].mean().round(3),'mean simple fall',(1-np.exp(E[:,1])).mean().round(3),'account mean/worst',E[:,4].mean().round(1),E[:,4].min().round(1))
print('worst real crash-order day, % of account',(REAL.kd*10).min().round(2),'days below -.2%',int((REAL.kd*10<-.2).sum()))
D=pd.concat([pd.read_pickle(f) for f in glob.glob('/tmp/pr/exam_?.pkl')]); g=D[D.name.isin(['base','k85'])&(D.ver=='3')].groupby(['fam','name']).fall.median().unstack(); print('plain 85% size, CORE typical fall by family'); print(g.round(2).to_string())
M,I,X0=real()
for a in('2015-10-01','2020-01-01'): on=(RD>=a)&(RD<='2025-06-26'); r=one3(M,X0,'3',dict(k=.85),{})[0][on]; print('CORE at 85% from',a,round(float(cagr(r)),1),round(float(fall(r)),2))
