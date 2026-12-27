import pickle,numpy as np
a,b=[pickle.load(open(f'/tmp/rv2/r1_{v}.pkl','rb')) for v in('old','new')]
same=lambda k:np.array_equal(a[k],b[k],equal_nan=True)
q=[k for k in a if k[0]!='rnd']; print('real/plain:',len(q),'same',sum(map(same,q)),[k for k in q if not same(k)]); print('v2 closings',a['v2'][-1,13])
r=[k for k in a if k[0]=='rnd']; cl={k:a[k][-1,13] for k in r}; nc=[k for k in r if cl[k]==0]; wc=[k for k in r if cl[k]>0]
print('random: none closed',len(nc),'same',sum(map(same,nc)),'| closed',len(wc),'closings old',sum(cl[k] for k in wc),'new',sum(b[k][-1,13] for k in wc),'max in 200d old/new',max(cl[k] for k in wc) if wc else 0,max(b[k][-1,13] for k in wc) if wc else 0)
