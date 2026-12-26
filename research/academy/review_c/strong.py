from learner_c import *
D=[[],[]]
for s in range(1000,2500):
    g,w,u,c,ci,pts=world('strong',s); f=.03/365; x=[go(g,w,u,c,f,*o)[0] for o in((.02,False,0.),(.05,True,2.5))]; e=[eq(y,g-w*f) for y in x]; D[0].append(e[1]-e[0]); D[1].append(ci)
d,k=map(np.array,D); print('strong, corrected less present, 1500 fresh worlds',d.mean().round(2),(d.std()/len(d)**.5).round(2),'by situation',[d[k==i].mean().round(2) for i in range(4)])
