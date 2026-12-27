from lab import *
ready(); rng=np.random.default_rng(3)
# look-ahead: change everything from day T on; sizes up to T+1 must not move
bad=0
for b in 'ABC':
    r=world(b,'reversing',5)[0]; T=4000; r2=[z.copy() for z in r]; r2[0][T:]=rng.permutation(r2[0][T:])*3; r2[1][T:]=.3; r2[4][T+2:]=~r2[4][T+2:]
    for o in (dict(years=20),dict(years=20,coord=1)): a=soft.run(r,**o); c=soft.run(r2,**o); bad=max(bad,abs(a[1][:T+2]-c[1][:T+2]).max()); assert abs(a[1][T+2:]-c[1][T+2:]).max()>0
print('largest change of an earlier size',bad)
R=[]
for b in 'ABC':
    for s in range(13100,13250):
        r,rr,ci,pts,ch=world(b,'none',s); g,w,f,u,c,_=r; ge=g-w*f; x,sz,F,ev,EB=soft.run(r,years=20); up=np.zeros(4)
        eq=lambda x:100*Y*((ge+x).mean()/(ge+x).std()-ge.mean()/ge.std())*ge.std()
        used=np.where(c[:,:4],F,0).sum(1); m=np.clip(1-.5*used,.5,1.15); al=np.where(sz<m-1e-6,sz,1.); L=aw.follow(np.where(m<1,m,1.),g,w,f,u); M=aw.follow(np.where(m>1,m,1.),g,w,f,u); Al=aw.follow(al,g,w,f,u)
        free=aw.follow(sz,g,w,f,0*u); R.append(dict(b=b,all=eq(x),without_costs=eq(free),less=eq(L),more=eq(M),alarm=eq(Al),cutdays=(sz[w>0]<1).mean(),moredays=(sz[w>0]>1).mean(),unchanged=eq(jl0.run(r)[0])))
D=pd.DataFrame(R); print(D.groupby('b').mean().round(3)); print(D.groupby('b').sem().round(3))
