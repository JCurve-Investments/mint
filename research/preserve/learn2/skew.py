from two import *
lab.ready(); o=[]
for b in 'ABC':
    for s in range(19000,19150):
        r1,r6,h,*_=world(b,'none',s); on=r1[1]>0; ge=(r1[0]-r1[1]*r1[2])[on]; d=dict(b=b,mean_day=1e4*ge.mean(),middle_day=1e4*np.median(ge),skew=((ge-ge.mean())**3).mean()/ge.std()**3)
        for k,nu in (('P1',0),('P1w',4)): m=soft2.run(r1,nu=nu,**P1)[1][on]; d[k+' cuts']=(m<1).mean(); d[k+' holds more']=(m>1).mean()
        o.append(d)
print(pd.DataFrame(o).groupby('b').mean().round(3).to_string())
