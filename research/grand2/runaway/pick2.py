from pick import *
def line(v,**k):
    r=dict(k)
    for p,z in v.groupby('per'):
        m,s=se(z.g,np.ones(len(z)),z); r|={'n'+p:len(z),'ev'+p:z.event.nunique(),'g'+p:m,'t'+p:m/s}
        for cap in(100,300,1000):
            w=np.minimum(z['size'],cap); mw,sw=se(z.g,w,z); ms,ss=se(z.gs,w,z); r|={f'w{cap}{p}':mw,f't{cap}{p}':mw/sw,f'usd{cap}{p}':(z.g*w).sum()/100/YR[p]}
        w=np.minimum(z['size'],100);ms,ss=se(z.gs,w,z);r['str'+p]=ms*w.sum()/100/YR[p]
    return r
if __name__=="__main__":
    X=[Data("design"),Data("late")];R=[]
    for D in(25,30,35,40,45,50):
        f=pd.concat([x.fills(D,False,mn=True,look=24) for x in X],ignore_index=True); f=f[f['cat'].astype(str)!='Financials']
        for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
        f=early(f); f.to_parquet(S+f'q_{D}.parquet')
        for Y in(0,1):
            z=f[f.Y==Y]
            for nm,k in [(f'dated cut {c}',z.dated&(z.tocut>=c)) for c in(1,-1,-3,-5,-7,-9,-11,-13)]+[('undated',~z.dated),('dated-5+undated',~z.dated|(z.tocut>=-5)),('undated no leaky',~z.dated&z['cat'].isin(['Economics','Climate and Weather','Crypto','Companies','Science and Technology'])),('all hours',z.dated|True)]:
                R.append(line(z[k],d=D,side='YES' if Y else 'NO',part=nm))
    R=pd.DataFrame(R);R.to_csv(H+'/out/pick2.csv',index=False,float_format='%.3f')
    for p in 'ABC': print(p);print(R[R.d.isin([30,35,40,50])][['d','side','part']+[c for c in R if c.endswith(p)]].round(1).to_string(index=False))
